############
#
# Copyright (c) 2024-2026 Maxim Yudayev and KU Leuven eMedia Lab
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
#
# Created 2024-2025 for the KU Leuven AidWear, AidFOG, and RevalExo projects
# by Maxim Yudayev [https://yudayev.com].
#
# ############

from collections import OrderedDict
from dataclasses import dataclass, field
from io import TextIOWrapper
from subprocess import Popen, PIPE, DEVNULL, TimeoutExpired
import os
import time
import asyncio
import concurrent.futures
import h5py
import numpy as np
from typing import Dict
from multiprocessing.synchronize import Event as _Event
from loguru import logger

from hermes.utils.log import configure_process_logger

try:
    import ffmpeg
except ImportError as e:
    logger.opt(exception=e).warning(
        "FFmpeg not installed; streaming video/audio will fail if configured"
    )
try:
    # For Python 3.8+
    from importlib.metadata import PackageNotFoundError, version
except ImportError:
    # For Python < 3.8
    from importlib_metadata import PackageNotFoundError, version  # type: ignore
try:
    __version__ = version("pysio-hermes")
except PackageNotFoundError:
    __version__ = "NA"

from hermes.base.data_container import DataContainer
from hermes.base.storage.storage_interface import StorageInterface
from hermes.base.storage.storage_states import StorageStateMachine
from hermes.utils.time_utils import get_time, get_time_str, parse_duration_s
from hermes.utils.dict_utils import convert_dict_values_to_str
from hermes.utils.types import (
    LoggingSpec,
    DataContainerInfo,
    VideoWriter,
    AudioWriter,
    CsvWriter,
    VideoFormatEnum,
    AudioFormatEnum,
)


@dataclass
class _WriterSet:
    """Encapsulates all open file handles, FFmpeg subprocesses, and HDF5 indices for a single file chunk."""

    chunk_index: int
    start_time_s: float
    hdf5_writer: h5py.File | None = None
    hdf5_filepath: str | None = None
    next_data_indices_hdf5: OrderedDict[
        str, OrderedDict[str, OrderedDict[str, int]]
    ] = field(default_factory=OrderedDict)
    video_writers: dict[str, VideoWriter] = field(default_factory=dict)
    video_filepaths: list[str] = field(default_factory=list)
    audio_writers: dict[str, AudioWriter] = field(default_factory=dict)
    audio_filepaths: list[str] = field(default_factory=list)
    csv_writers: dict[str, CsvWriter] = field(default_factory=dict)
    csv_writer_metadata: TextIOWrapper | None = None
    csv_filepaths: list[str] = field(default_factory=list)


class Storage(StorageInterface):
    """Manages IO operations of all `Node`s data.

    Flushes data periodically for continuous operation and clears from memory
    to reduce RAM usage, or all at once if user guarantees enough memory.
    In continuous mode, will flush leftover data once the program is stopped.

    Logs video and audio data with FFmpeg to MKV/MP4 and MP3, respectively.
    Logs all other sensor data in a single hierarchical HDF5 file.
    CSV format is also supported, but discouraged -> creates file per data bundle.

    If data channel elements contain a burst of samples of `sample_size`,
    will automatically unroll it.

    Will fail if no FFmpeg is installed on the system.
    """

    # Initialize variables that will guide the process that will do stream/dump logging of data available in the `Stream` objects.
    #   Main thread will listen to the sockets and put files to the `Stream` objects.
    _is_streaming: bool  # whether periodic writing is active.
    _is_flush: bool  # whether remaining data at the end should now be flushed.
    _is_finished: bool  # whether the logging loop is finished and all data was flushed.

    # Initialize the logging writers.
    _thread_pool: concurrent.futures.ThreadPoolExecutor
    _rotation_executor: concurrent.futures.ThreadPoolExecutor | None = None
    _active_writers: _WriterSet | None = None
    _next_writer_future: concurrent.futures.Future[_WriterSet] | None = None
    _closing_futures: list[concurrent.futures.Future[None]]
    _rotation_period_s: float | None = None
    _session_start_mono: float | None = None
    _session_end_mono: float | None = None
    _bundle_sample_counts: OrderedDict[tuple[str, str], int]
    _unfinalized_files: int = 0

    def __init__(
        self,
        log_tag: str,
        spec: LoggingSpec,
        data_containers: Dict[str, DataContainerInfo],
        is_cleanup_event: _Event,
    ):
        """Constructor of the Storage component responsible for all IO.

        Args:
            log_tag (str): Filename prefix.
            spec (LoggingSpec): Specifies what and how to store to disk.
            data_containers (Dict[str, DataContainerInfo]): Dictionary of per-bundle metadata required
                to rebuild the `DataContainer` object in the `Storage` subprocess.
            is_cleanup_event (Event): Multiprocessing flag used to indicate by the parent `Node`
                to the `Storage` subprocess to clean up and flush all remaining data to disk.
        """
        self._log_tag = log_tag
        self._spec = spec
        self._is_cleanup_event = is_cleanup_event
        self._rotation_period_s = (
            parse_duration_s(self._spec.rotation_period)
            if self._spec.rotation_period is not None
            else None
        )
        self._active_writers = None
        self._rotation_executor = None
        self._next_writer_future = None
        self._closing_futures = []
        self._session_start_mono = None
        self._session_end_mono = None
        self._bundle_sample_counts = OrderedDict()
        self._unfinalized_files = 0

        self._data_containers: Dict[str, DataContainer] = {}
        for node_name, data_container_reconstructor in data_containers.items():
            self._data_containers[node_name] = DataContainer.create_from_metadata(
                data_container_reconstructor
            )

        # Create the log directory if needed.
        if self._is_to_stream() or self._is_to_dump():
            os.makedirs(self._spec.log_dir, exist_ok=True)

    def __call__(self) -> None:
        """Callable that runs main FSM loop.

        Runs continuously, ignoring Ctrl+C interrupt, until owner Node triggers an exit.
        """
        configure_process_logger(
            log_dir=self._spec.log_dir,
            node_id=f"{self._log_tag}_storage",
        )
        try:
            self._sm = StorageStateMachine(self, self._data_containers)
            while self._sm.is_continue():
                self._sm.run()
            logger.bind(log_tag=self._log_tag).info("Storage safely exited")
        except Exception:
            logger.bind(log_tag=self._log_tag).opt(exception=True).critical(
                "Storage process crashed with an uncaught exception"
            )
            raise
        finally:
            logger.complete()

    def cleanup(self) -> None:
        """Stop stream-logging and wait for it to finish.

        Will stop stream-logging, if it is active.
        Will trigger data dump, if configured.
        `Node` pushing data to the `DataContainer` should stop adding new data before cleaning up `Storage`.
        """
        self._stop_stream_logging()
        self._log_stop_time_s = get_time()

    ############################
    ###### FSM OPERATIONS ######
    ############################
    def _initialize(self, data_containers: OrderedDict[str, DataContainer]) -> None:
        self._hdf5_log_length_increment = 10000
        self._data_containers = data_containers
        self._timesteps_before_solidified: OrderedDict[
            str, OrderedDict[str, OrderedDict[str, int]]
        ] = OrderedDict()
        for tag in data_containers.keys():
            # Initialize a record of what indices have been logged,
            #  and how many timesteps to stay behind of the most recent step (if needed).
            self._timesteps_before_solidified.setdefault(tag, OrderedDict())

    def _is_to_stream(self) -> bool:
        return (
            self._spec.stream_csv
            or self._spec.stream_hdf5
            or self._spec.stream_video
            or self._spec.stream_audio
        )

    def _is_to_dump(self) -> bool:
        return (
            self._spec.dump_csv
            or self._spec.dump_hdf5
            or self._spec.dump_video
            or self._spec.dump_audio
        )

    def _start_stream_logging(self) -> None:
        self._active_writers = self._open_writer_set(chunk_index=0)
        self._init_log_indices()
        self._thread_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=max(
                1,
                sum(map(lambda x: x.get_num_bundles(), self._data_containers.values())),
            )
        )
        if self._rotation_period_s is not None:
            self._rotation_executor = concurrent.futures.ThreadPoolExecutor(
                max_workers=2
            )
        self._next_writer_future = None
        self._closing_futures = []
        self._unfinalized_files = 0
        self._session_start_mono = time.monotonic()
        self._session_end_mono = None
        self._is_streaming = True
        self._is_flush = False
        self._is_finished = False

    def _stop_stream_logging(self) -> None:
        self._is_streaming = False
        self._is_flush = True

    def _start_dump_logging(self) -> None:
        # Log all data.
        # Will basically enable periodic stream-logging,
        #   but will set self._is_flush and self._is_streaming such that
        #   it seems like the experiment ended and just a final flush is required.
        #   This will cause the stream-logging in self._log_data()
        #   to fetch and write any outstanding data, which is all data since
        #   none is written yet.  It will then exit after the single write.
        # Pretend like the dumping options are actually streaming options.
        self._spec.stream_csv = self._spec.dump_csv
        self._spec.stream_hdf5 = self._spec.dump_hdf5
        self._spec.stream_video = self._spec.dump_video
        self._spec.stream_audio = self._spec.dump_audio
        # Dump mode writes all buffered data once at shutdown; rotation does not apply.
        self._rotation_period_s = None
        self._active_writers = self._open_writer_set(chunk_index=0)
        # Clear the is_finished flag in case dump is run after stream so the log loop
        #   can run once to flush all logged data that wasn't stream-logged.
        self._is_finished = False
        self._unfinalized_files = 0
        self._session_start_mono = time.monotonic()
        self._session_end_mono = None
        # Initialize indices and log all of the data.
        self._init_log_indices()
        self._thread_pool = concurrent.futures.ThreadPoolExecutor(
            max_workers=max(
                1,
                sum(map(lambda x: x.get_num_bundles(), self._data_containers.values())),
            )
        )

    def _wait_till_flush(self) -> None:
        while not self._is_flush:
            time.sleep(self._spec.stream_period_s)

    def _release_thread_pool(self) -> None:
        self._thread_pool.shutdown()
        if self._rotation_executor is not None:
            self._rotation_executor.shutdown()
            self._rotation_executor = None

    #############################
    ###### FILE OPERATIONS ######
    #############################
    def _init_log_indices(self) -> None:
        """Initialize the data indices to fetch for logging

        Will record the next data indices that should be fetched for each bundle,
        and the number of timesteps that each bundle needs before data is solidified.
        """
        self._bundle_sample_counts = OrderedDict()
        for node_name, container in self._data_containers.items():
            container_info = container.get_info_all()
            for bundle_name, bundle_info in container_info.bundles.items():
                if bundle_name in container_info.bundles_not_to_write:
                    continue
                self._bundle_sample_counts[(node_name, bundle_name)] = 0
                self._timesteps_before_solidified[node_name][bundle_name] = (
                    OrderedDict()
                )
                for channel_name, channel_info in bundle_info.channels.items():
                    self._timesteps_before_solidified[node_name][bundle_name][
                        channel_name
                    ] = channel_info.timesteps_before_solidified

    def _format_filename_base(self, base: str, chunk_index: int) -> str:
        """Append zero-padded chunk index suffix when file rotation is enabled."""
        if self._rotation_period_s is not None:
            return "%s_%d" % (base, chunk_index)
        return base

    def _open_writer_set(self, chunk_index: int) -> _WriterSet:
        """Open a complete set of writers (CSV, HDF5, video, audio) for a chunk."""
        start_time_s = self._spec.log_time_s if chunk_index == 0 else get_time()
        writer_set = _WriterSet(chunk_index=chunk_index, start_time_s=start_time_s)
        try:
            if self._spec.stream_csv:
                self._init_files_csv(writer_set)
            if self._spec.stream_hdf5:
                self._init_files_hdf5(writer_set)
            if self._spec.stream_video:
                self._init_files_video(writer_set)
            if self._spec.stream_audio:
                self._init_files_audio(writer_set)
        except Exception:
            self._discard_writer_set(writer_set)
            raise
        return writer_set

    def _count_open_writers(self, writer_set: _WriterSet) -> int:
        """Count currently open file/subprocess writers in a writer set."""
        return (
            int(writer_set.hdf5_writer is not None)
            + len(writer_set.video_writers)
            + len(writer_set.audio_writers)
            + len(writer_set.csv_writers)
        )

    def _finalize_writer_set(self, writer_set: _WriterSet) -> None:
        """Write metadata and cleanly flush/close all writers in a chunk."""
        try:
            self._log_metadata(writer_set)
            self._close_files(writer_set)
        except Exception:
            self._unfinalized_files += max(1, self._count_open_writers(writer_set))
            raise

    def _discard_writer_set(self, writer_set: _WriterSet) -> None:
        """Close and delete unused pre-opened files from a standby writer set."""
        if writer_set.hdf5_writer is not None:
            try:
                writer_set.hdf5_writer.close()
            finally:
                writer_set.hdf5_writer = None
        if writer_set.hdf5_filepath is not None:
            try:
                os.remove(writer_set.hdf5_filepath)
            except FileNotFoundError:
                pass

        for video_writer in writer_set.video_writers.values():
            if video_writer.subproc.stdin is not None:
                try:
                    video_writer.subproc.stdin.close()
                except OSError:
                    pass
            try:
                video_writer.subproc.wait(timeout=5)
            except TimeoutExpired:
                video_writer.subproc.terminate()
                video_writer.subproc.wait()

        writer_set.video_writers.clear()
        for filepath in writer_set.video_filepaths:
            try:
                os.remove(filepath)
            except FileNotFoundError:
                pass

        for audio_writer in writer_set.audio_writers.values():
            if audio_writer.subproc.stdin is not None:
                try:
                    audio_writer.subproc.stdin.close()
                except OSError:
                    pass
            try:
                audio_writer.subproc.wait(timeout=5)
            except TimeoutExpired:
                audio_writer.subproc.terminate()
                audio_writer.subproc.wait()

        writer_set.audio_writers.clear()
        for filepath in writer_set.audio_filepaths:
            try:
                os.remove(filepath)
            except FileNotFoundError:
                pass

        for stream_writer in writer_set.csv_writers.values():
            stream_writer.file.close()

        writer_set.csv_writers.clear()
        if writer_set.csv_writer_metadata is not None:
            writer_set.csv_writer_metadata.close()
            writer_set.csv_writer_metadata = None
        for filepath in writer_set.csv_filepaths:
            try:
                os.remove(filepath)
            except FileNotFoundError:
                pass

    def _reap_closing_futures(self) -> None:
        """Collect completed background close tasks and surface any exceptions."""
        pending: list[concurrent.futures.Future[None]] = []
        for future in self._closing_futures:
            if future.done():
                future.result()
            else:
                pending.append(future)
        self._closing_futures = pending

    def _init_files_csv(self, writer_set: _WriterSet) -> int:
        """Create and initialize CSV files.

        Will have a separate file for each channel of each device.
        Currently assumes that bundle names are unique across all nodes.

        Returns:
            int: Number of initialized writers.
        """
        num_writers: int = 0
        for node_name, container in self._data_containers.items():
            container_info = container.get_info_all()
            for bundle_name, bundle_info in container_info.bundles.items():
                if bundle_name in container_info.bundles_not_to_write:
                    continue
                for channel_name, channel_info in bundle_info.channels.items():
                    # Skip saving video or audio in a CSV.
                    if channel_info.is_video or channel_info.is_audio:
                        continue
                    filename_base = self._format_filename_base(
                        "%s_%s_%s" % (self._log_tag, bundle_name, channel_name),
                        writer_set.chunk_index,
                    )
                    filename_csv = "%s.csv" % filename_base
                    filepath_csv = os.path.join(self._spec.log_dir, filename_csv)
                    csv_file = open(filepath_csv, "w")
                    writer_set.csv_filepaths.append(filepath_csv)
                    writer_set.csv_writers[
                        "/".join([node_name, bundle_name, channel_name])
                    ] = CsvWriter(csv_file, node_name, bundle_name, channel_name)
                    num_writers += 1

        # Open a writer for a CSV metadata file.
        metadata_base = self._format_filename_base(
            "%s__metadata" % self._log_tag,
            writer_set.chunk_index,
        )
        filename_csv = "%s.csv" % metadata_base
        filepath_csv = os.path.join(self._spec.log_dir, filename_csv)
        writer_set.csv_writer_metadata = open(filepath_csv, "w")
        writer_set.csv_filepaths.append(filepath_csv)

        # Write CSV headers.
        for (
            csv_file,
            node_name,
            bundle_name,
            channel_name,
        ) in writer_set.csv_writers.values():
            # First check if custom header titles have been specified.
            channel_info = self._data_containers[node_name].get_info(
                bundle_name, channel_name
            )
            sample_size = channel_info.shm_buffer_metadata.sample_size
            if (
                isinstance(channel_info.data_notes, dict)
                and DataContainer.metadata_data_headings_key in channel_info.data_notes
            ):
                data_headers = channel_info.data_notes[
                    DataContainer.metadata_data_headings_key
                ]
            else:
                # Write a number of data headers based on how many values are in each data sample.
                # Each sample may be a matrix that will be unwrapped into columns,
                #  so label headers as i-j where i is the original matrix row
                #  and j is the original matrix column (and if more than 2D keep adding more).
                data_headers = []
                subs = np.unravel_index(range(0, np.prod(sample_size)), sample_size)
                subs = np.stack(subs).T
                for header_index in range(subs.shape[0]):
                    header = "Data Entry "
                    for sub_index in range(subs.shape[1]):
                        header += "%d-" % subs[header_index, sub_index]
                    header = header.strip("-")
                    data_headers.append(header)
            csv_file.write(",")
            csv_file.write(",".join(data_headers))
        return num_writers

    def _init_files_hdf5(self, writer_set: _WriterSet) -> int:
        """Create and initialize a hierarchical HDF5 file.

        Will have a single file for all `Node`s from all devices.
        Currently assumes that bundle names are unique across all `Node`s.

        Returns:
            int: Number of initialized writers.
        """
        filename_base = self._format_filename_base(
            self._log_tag, writer_set.chunk_index
        )
        filename_hdf5 = "%s.hdf5" % filename_base
        filepath_hdf5 = os.path.join(self._spec.log_dir, filename_hdf5)
        num_to_append = 0
        while os.path.exists(filepath_hdf5):
            num_to_append += 1
            filename_hdf5 = "%s_%d.hdf5" % (filename_base, num_to_append)
            filepath_hdf5 = os.path.join(self._spec.log_dir, filename_hdf5)
        writer_set.hdf5_filepath = filepath_hdf5
        writer_set.hdf5_writer = h5py.File(filepath_hdf5, "w")
        # Create a dataset for each data key of each stream of each device.
        for node_name, container in self._data_containers.items():
            node_group = writer_set.hdf5_writer.create_group(node_name)
            writer_set.next_data_indices_hdf5.setdefault(node_name, OrderedDict())
            container_info = container.get_info_all()
            for bundle_name, bundle_info in container_info.bundles.items():
                if bundle_name in container_info.bundles_not_to_write:
                    continue
                device_group = node_group.create_group(bundle_name)
                writer_set.next_data_indices_hdf5[node_name][bundle_name] = (
                    OrderedDict()
                )
                for channel_name, channel_info in bundle_info.channels.items():
                    # Skip saving video and audio in the HDF5.
                    if channel_info.is_video or channel_info.is_audio:
                        continue
                    writer_set.next_data_indices_hdf5[node_name][bundle_name][
                        channel_name
                    ] = 0
                    # The main data has specifications defined by stream_info.
                    sample_size = channel_info.shm_buffer_metadata.sample_size
                    data_type = channel_info.shm_buffer_metadata.data_type
                    # Create the dataset.
                    device_group.create_dataset(
                        name=channel_name,
                        shape=(self._hdf5_log_length_increment, *sample_size),
                        maxshape=(None, *sample_size),
                        dtype=data_type,
                        chunks=True,
                    )
        return 1

    def _init_files_video(self, writer_set: _WriterSet) -> int:
        """Create and initialize video writers, one for each device.

        Will fail if no FFmpeg installed.

        Raises:
            ValueError: When no supported codec specification was provided in config file.

        Returns:
            int: Number of initialized writers.
        """
        if self._spec.video_codec is None:
            raise ValueError(
                "Must provide video codec specification when streaming video."
            )

        num_writers: int = 0
        for node_name, container in self._data_containers.items():
            container_info = container.get_info_all()
            for bundle_name, bundle_info in container_info.bundles.items():
                if bundle_name in container_info.bundles_not_to_write:
                    continue
                for channel_name, channel_info in bundle_info.channels.items():
                    # Skip non-video streams.
                    if not channel_info.is_video:
                        continue
                    # Create a unique file.
                    filename_base = self._format_filename_base(
                        "%s_%s" % (self._log_tag, bundle_name),
                        writer_set.chunk_index,
                    )
                    filename_video = "%s.mkv" % (filename_base)
                    filepath_video = os.path.join(self._spec.log_dir, filename_video)
                    num_to_append = 0
                    while os.path.exists(filepath_video):
                        num_to_append += 1
                        filename_video = "%s_%02d.mkv" % (filename_base, num_to_append)
                        filepath_video = os.path.join(
                            self._spec.log_dir, filename_video
                        )
                    # Create a video writer.
                    frame_height = channel_info.shm_buffer_metadata.sample_size[0]
                    frame_width = channel_info.shm_buffer_metadata.sample_size[1]
                    fps = channel_info.sampling_rate_hz
                    video_format: VideoFormatEnum = channel_info.video_format
                    input_stream_format: str = video_format.value.write_format
                    input_stream_pix_fmt: str = video_format.value.pixel_format
                    metadata_entries = [
                        ("title", "/".join(self._spec.experiment.values())),
                        (
                            "date",
                            get_time_str(writer_set.start_time_s, "%Y-%m-%d"),
                        ),
                        (
                            "comment",
                            "HERMES multi-modal data acquisition system recording",
                        ),
                        *map(
                            lambda tup: ("X%s" % tup[0], tup[1]),
                            list(self._spec.experiment.items()),
                        ),
                        ("Xencoder", self._spec.video_codec.codec_name),
                        ("Xencoded-by", f"HERMES v{__version__}"),
                    ]
                    if self._rotation_period_s is not None:
                        metadata_entries.append(
                            ("Xchunk-index", str(writer_set.chunk_index))
                        )
                    metadata_dict = {
                        "metadata:g:%d" % i: "%s=%s" % (k, v)
                        for i, (k, v) in enumerate(metadata_entries)
                    }
                    # Make a subprocess pipe to FFMPEG that streams in our frames and encode them into a video.
                    video_stream = ffmpeg.input(
                        "pipe:",  # type: ignore
                        format=input_stream_format,
                        pix_fmt=input_stream_pix_fmt,  # color format of piped input frames.
                        s="{}x{}".format(
                            frame_width, frame_height
                        ),  # size of frames from the sensor.
                        framerate=fps,
                        cpucount=self._spec.video_codec.num_cpu,
                        **(self._spec.video_codec.input_options or {}),
                    )
                    # TODO: use this to stream encoded video into a local file, and also as RTSP stream to the GUI.
                    # video_stream = ffmpeg.filter_multi_output
                    video_stream = ffmpeg.output(
                        video_stream,  # type: ignore
                        filename=filepath_video,
                        vcodec=self._spec.video_codec.codec_name,
                        pix_fmt=self._spec.video_codec.pix_format,
                        cpucount=self._spec.video_codec.num_cpu,  # prevent ffmpeg from suffocating the processor.
                        **(self._spec.video_codec.output_options or {}),
                        **metadata_dict,
                    )
                    video_stream = video_stream.global_args("-hide_banner")
                    pipe_out_target = DEVNULL if self._spec.is_quiet else None
                    args = ffmpeg.compile(video_stream)
                    video_subproc: Popen = Popen(
                        args,
                        stdin=PIPE,
                        stdout=pipe_out_target,
                        stderr=pipe_out_target,
                    )
                    # Store the writer.
                    writer_set.video_filepaths.append(filepath_video)
                    writer_set.video_writers[
                        "/".join([node_name, bundle_name, channel_name])
                    ] = VideoWriter(video_subproc, node_name, bundle_name, channel_name)
                    num_writers += 1
        return num_writers

    def _init_files_audio(self, writer_set: _WriterSet) -> int:
        """Create and initialize audio writers, one for each device.

        Will fail if no FFmpeg installed.

        Raises:
            ValueError: When no supported codec specification was provided in config file.

        Returns:
            int: Number of initialized writers.
        """
        num_writers: int = 0
        for node_name, container in self._data_containers.items():
            container_info = container.get_info_all()
            for bundle_name, bundle_info in container_info.bundles.items():
                if bundle_name in container_info.bundles_not_to_write:
                    continue
                for channel_name, channel_info in bundle_info.channels.items():
                    # Skip non-audio streams.
                    if not channel_info.is_audio:
                        continue

                    # Determine audio format configs.
                    audio_format: AudioFormatEnum = channel_info.audio_format
                    ext = audio_format.value.extension
                    sample_format = audio_format.value.sample_format
                    write_format = audio_format.value.write_format
                    codec = audio_format.value.codec
                    rate = float(channel_info.sampling_rate_hz)
                    num_audio_channels = channel_info.num_audio_channels

                    # Create a unique file.
                    filename_base = self._format_filename_base(
                        "%s_%s" % (self._log_tag, bundle_name),
                        writer_set.chunk_index,
                    )
                    filename_audio = "%s.%s" % (filename_base, ext)
                    filepath_audio = os.path.join(self._spec.log_dir, filename_audio)
                    num_to_append = 0
                    while os.path.exists(filepath_audio):
                        num_to_append += 1
                        filename_audio = "%s_%02d.%s" % (
                            filename_base,
                            num_to_append,
                            ext,
                        )
                        filepath_audio = os.path.join(
                            self._spec.log_dir, filename_audio
                        )

                    # Create an audio writer.
                    metadata_entries = [
                        ("title", "/".join(self._spec.experiment.values())),
                        (
                            "date",
                            get_time_str(writer_set.start_time_s, "%Y-%m-%d"),
                        ),
                        (
                            "comment",
                            "HERMES multi-modal data acquisition system recording",
                        ),
                        *map(
                            lambda tup: ("X%s" % tup[0], tup[1]),
                            list(self._spec.experiment.items()),
                        ),
                        ("Xencoder", codec),
                        ("Xencoded-by", f"HERMES v{__version__}"),
                    ]
                    if self._rotation_period_s is not None:
                        metadata_entries.append(
                            ("Xchunk-index", str(writer_set.chunk_index))
                        )
                    metadata_dict = {
                        "metadata:g:%d" % i: "%s=%s" % (k, v)
                        for i, (k, v) in enumerate(metadata_entries)
                    }
                    # Make a subprocess pipe to FFMPEG that streams in our frames and encode them into an audio.
                    audio_stream = ffmpeg.input(
                        "pipe:",  # type: ignore
                        format=write_format,
                        ar=rate,
                        ac=num_audio_channels,
                        cpucount=1,
                    )
                    # TODO: use this to stream encoded audio into a local file, and also as RTSP stream to the GUI.
                    # audio_stream = ffmpeg.filter_multi_output
                    audio_stream = ffmpeg.output(
                        audio_stream,  # type: ignore
                        filename=filepath_audio,
                        acodec=codec,
                        sample_fmt=sample_format,
                        cpucount=1,  # prevent ffmpeg from suffocating the processor.
                        **metadata_dict,
                    )
                    audio_stream = audio_stream.global_args("-hide_banner")
                    pipe_out_target = DEVNULL if self._spec.is_quiet else None
                    args = ffmpeg.compile(audio_stream)
                    audio_subproc: Popen = Popen(
                        args,
                        stdin=PIPE,
                        stdout=pipe_out_target,
                        stderr=pipe_out_target,
                    )
                    # Store the writer.
                    writer_set.audio_filepaths.append(filepath_audio)
                    writer_set.audio_writers[
                        "/".join([node_name, bundle_name, channel_name])
                    ] = AudioWriter(audio_subproc, node_name, bundle_name, channel_name)
                    num_writers += 1
        return num_writers

    def _log_metadata_csv(self, writer_set: _WriterSet) -> None:
        """Add experiment metadata on the CSV files.

        TODO: validate logic.
        """
        for node_name, container in self._data_containers.items():
            container_info = container.get_info_all()
            for bundle_name, bundle_info in container_info.bundles.items():
                if bundle_name in container_info.bundles_not_to_write:
                    continue
                # Get data notes for each stream.
                for channel_name, channel_info in bundle_info.channels.items():
                    data_notes = channel_info.data_notes
                    if isinstance(data_notes, dict):
                        container_metadata = data_notes
                    else:
                        container_metadata = {"data_notes": data_notes}

                    container_metadata = convert_dict_values_to_str(
                        container_metadata, preserve_nested_dicts=False
                    )
                    # Write the container-level metadata.
                    if writer_set.csv_writer_metadata is not None:
                        writer_set.csv_writer_metadata.write("\n")
                        writer_set.csv_writer_metadata.write(
                            "Stream Name,%s" % (channel_name)
                        )
                        for meta_key, meta_value in container_metadata.items():
                            writer_set.csv_writer_metadata.write("\n")
                            writer_set.csv_writer_metadata.write(
                                '%s,"%s"' % (str(meta_key), str(meta_value))
                            )
                        writer_set.csv_writer_metadata.write("\n")

    def _log_metadata_hdf5(self, writer_set: _WriterSet) -> None:
        """Add experiment metadata on the HDF5 file."""
        raw_metadata = {
            **self._spec.experiment,
            "Date": get_time_str(writer_set.start_time_s, "%Y-%m-%d"),
            "Time": get_time_str(writer_set.start_time_s, "%H-%M-%S"),
            "Comment": "HERMES multi-modal data acquisition system recording",
            "Version": __version__,
        }
        if self._rotation_period_s is not None:
            raw_metadata["ChunkIndex"] = str(writer_set.chunk_index)
            raw_metadata["RotationPeriod"] = str(self._spec.rotation_period)
        file_metadata = convert_dict_values_to_str(
            raw_metadata,
            preserve_nested_dicts=False,
        )
        if writer_set.hdf5_writer is not None:
            file_group = writer_set.hdf5_writer["/"]
            file_group.attrs.update(file_metadata)
            # Add metadata per stream.
            # Flatten and prune the dictionary to make it HDF5 compatible.
            for node_name, container in self._data_containers.items():
                # Add the class name.
                container_metadata = convert_dict_values_to_str(
                    {DataContainer.metadata_class_name_key: type(container).__name__},
                    preserve_nested_dicts=False,
                )
                node_group = writer_set.hdf5_writer["/".join([node_name])]
                node_group.attrs.update(container_metadata)
                container_info = container.get_info_all()
                for bundle_name, bundle_info in container_info.bundles.items():
                    if bundle_name in container_info.bundles_not_to_write:
                        continue
                    # NOTE: no per-bundle metadata for now.
                    # Get data notes for each channel.
                    for channel_name, channel_info in bundle_info.channels.items():
                        try:
                            channel_group = writer_set.hdf5_writer[
                                "/".join([node_name, bundle_name, channel_name])
                            ]
                            data_notes = channel_info.data_notes
                            if isinstance(data_notes, dict):
                                channel_metadata = data_notes
                            else:
                                channel_metadata = {"Notes": data_notes}
                            channel_metadata = convert_dict_values_to_str(
                                channel_metadata, preserve_nested_dicts=False
                            )
                            channel_group.attrs.update(channel_metadata)
                        except KeyError:  # a writer was not created for this stream.
                            pass

    def _log_metadata_video(self, writer_set: _WriterSet) -> None:
        """Add experiment metadata on the video files.

        Dummy method, metadata is written on instantiation.
        """
        pass

    def _log_metadata_audio(self, writer_set: _WriterSet) -> None:
        """Add experiment metadata on the audio files.

        Dummy method, metadata is written on instantiation.
        """
        pass

    def _log_metadata(self, writer_set: _WriterSet) -> None:
        """Convenience method to add metadata to all file types.

        Will include device-level metadata and any lower-level data notes.
        """
        self._log_metadata_csv(writer_set)
        self._log_metadata_hdf5(writer_set)
        self._log_metadata_video(writer_set)
        self._log_metadata_audio(writer_set)

    def _close_files_hdf5(self, writer_set: _WriterSet) -> None:
        """Flush/close the HDF5 file writer.

        Resizes datasets to remove extra empty rows.
        """
        if writer_set.hdf5_writer is not None:
            for node_name, container in self._data_containers.items():
                container_info = container.get_info_all()
                for bundle_name, bundle_info in container_info.bundles.items():
                    if bundle_name in container_info.bundles_not_to_write:
                        continue
                    for channel_name, channel_info in bundle_info.channels.items():
                        try:
                            dataset: h5py.Dataset = writer_set.hdf5_writer[
                                "/".join([node_name, bundle_name, channel_name])
                            ]  # type: ignore
                        except KeyError:  # a dataset was not created for this stream
                            continue
                        starting_index = writer_set.next_data_indices_hdf5[node_name][
                            bundle_name
                        ][channel_name]
                        ending_index = starting_index - 1
                        dataset.resize((ending_index + 1, *dataset.shape[1:]))
            writer_set.hdf5_writer.close()
            writer_set.hdf5_writer = None

    def _close_files_video(self, writer_set: _WriterSet) -> None:
        """Flush/close the video files writers."""
        for video_writer in writer_set.video_writers.values():
            if video_writer.subproc.stdin is not None:
                try:
                    video_writer.subproc.stdin.close()
                except OSError:
                    pass
            video_writer.subproc.wait()
        writer_set.video_writers = {}

    def _close_files_csv(self, writer_set: _WriterSet) -> None:
        """Flush/close the CSV file writers."""
        for stream_writer in writer_set.csv_writers.values():
            stream_writer.file.close()
        writer_set.csv_writers = {}
        if writer_set.csv_writer_metadata is not None:
            writer_set.csv_writer_metadata.close()
            writer_set.csv_writer_metadata = None

    def _close_files_audio(self, writer_set: _WriterSet) -> None:
        """Flush/close the audio file writers."""
        for audio_writer in writer_set.audio_writers.values():
            if audio_writer.subproc.stdin is not None:
                try:
                    audio_writer.subproc.stdin.close()
                except OSError:
                    pass
            audio_writer.subproc.wait()
        writer_set.audio_writers = {}

    def _close_files(self, writer_set: _WriterSet) -> None:
        """Convenience method to close all files writers."""
        self._close_files_csv(writer_set)
        self._close_files_hdf5(writer_set)
        self._close_files_video(writer_set)
        self._close_files_audio(writer_set)

    def _sync_write_hdf5(
        self,
        writer_set: _WriterSet,
        node_name: str,
        bundle_name: str,
        channel_name: str,
        view: np.ndarray,
    ) -> None:
        """Write provided data to the HDF5 file.

        Args:
            writer_set (_WriterSet): Active chunk's writer set.
            node_name (str): Valid unique tag of the `Node` owning the data.
            bundle_name (str): Valid data bundle name.
            channel_name (str): Valid data channel name.
            view (np.ndarray): View over contiguous memory of a batch of new samples.
        """
        try:
            dataset: h5py.Dataset = writer_set.hdf5_writer[
                "/".join([node_name, bundle_name, channel_name])
            ]  # type: ignore
        except KeyError:  # a dataset was not created for this stream
            return

        num_elements = view.shape[0]
        # Extend the dataset as needed while iterating over the `new_data`.
        start_index = writer_set.next_data_indices_hdf5[node_name][bundle_name][
            channel_name
        ]
        # Expand the dataset if needed.
        if not (start_index + num_elements < len(dataset)):
            dataset.resize(
                (
                    len(dataset) + max(self._hdf5_log_length_increment, num_elements),
                    *dataset.shape[1:],
                )
            )
        dataset[start_index : start_index + num_elements, :] = view
        # Write the new entries.
        # Update the next starting index to use.
        start_index += num_elements
        writer_set.next_data_indices_hdf5[node_name][bundle_name][channel_name] = (
            start_index
        )

        # Flush the file with the new data.
        writer_set.hdf5_writer.flush()

    def _sync_write_video(
        self,
        video_writer: Popen,
        view: np.ndarray,
    ) -> None:
        """Write provided data to the video files.

        Args:
            video_writer (Popen): FFmpeg writer corresponding to the video.
            view (np.ndarray): View over contiguous memory of a batch of new samples.
        """
        video_writer.stdin.write(view)  # type: ignore

    def _sync_write_csv(
        self,
        csv_writer: TextIOWrapper,
        view: np.ndarray,
    ) -> None:
        """Write provided data to the CSV file.

        Args:
            csv_writer (TextIOWrapper): Text file writer corresponding to the stream.
            view (np.ndarray): View over contiguous memory of a batch of new samples.
        """
        # Create a list of column entries to write.
        # Note that they should match the heading order in `_init_writing_csv()`.
        for row in view:
            to_write = view.reshape(1, -1).squeeze()
            # Write the new row.
            csv_writer.write("\n")
            csv_writer.write(",".join([str(x) for x in to_write]))
        csv_writer.flush()

    def _sync_write_audio(
        self,
        audio_writer: Popen,
        view: np.ndarray,
    ) -> None:
        """Write provided data to the audio files.

        Args:
            audio_writer (Popen): FFmpeg writer corresponding to the audio.
            view (np.ndarray): View over contiguous memory of a batch of new samples.
        """
        audio_writer.stdin.write(view)  # type: ignore

    def _write_data(
        self,
        container: DataContainer,
        node_name: str,
        bundle_name: str,
        is_flush: bool,
        writer_set: _WriterSet,
    ) -> None:
        """Routes channel data from an atomic bundle to the corresponding synchronous writer.

        Will synchronously write collected channels data to disk, releasing the atomic bundle at the end.
        """
        bundle_info = container.get_info_all().bundles[bundle_name]
        count_channel = (
            "toa_s"
            if "toa_s" in bundle_info.channels
            else next(iter(bundle_info.channels), None)
        )
        popped_samples = 0
        for channel_name, view in container.pop(bundle_name, is_flush=is_flush):
            if channel_name == count_channel:
                popped_samples += view.shape[0]
            channel_info = container.get_info(bundle_name, channel_name)
            if self._spec.stream_hdf5 and not (
                channel_info.is_video or channel_info.is_audio
            ):
                self._sync_write_hdf5(
                    writer_set=writer_set,
                    node_name=node_name,
                    bundle_name=bundle_name,
                    channel_name=channel_name,
                    view=view,
                )
            elif self._spec.stream_video and channel_info.is_video:
                self._sync_write_video(
                    video_writer=writer_set.video_writers[
                        "/".join([node_name, bundle_name, channel_name])
                    ].subproc,
                    view=view,
                )
            elif self._spec.stream_audio and channel_info.is_audio:
                self._sync_write_audio(
                    audio_writer=writer_set.audio_writers[
                        "/".join([node_name, bundle_name, channel_name])
                    ].subproc,
                    view=view,
                )
            elif self._spec.stream_csv and not (
                channel_info.is_video or channel_info.is_audio
            ):
                self._sync_write_csv(
                    csv_writer=writer_set.csv_writers[
                        "/".join([node_name, bundle_name, channel_name])
                    ].file,
                    view=view,
                )
        if popped_samples > 0:
            key = (node_name, bundle_name)
            self._bundle_sample_counts[key] = (
                self._bundle_sample_counts.get(key, 0) + popped_samples
            )

    async def _write_bundle(
        self,
        container: DataContainer,
        node_name: str,
        bundle_name: str,
        is_flush: bool,
        writer_set: _WriterSet,
    ):
        """Asynchronously write all data channels of a bundle to file in a coroutine.

        Will launch the coroutine concurrently with other bundles.
        """
        await asyncio.get_event_loop().run_in_executor(
            self._thread_pool,
            lambda: self._write_data(
                container=container,
                node_name=node_name,
                bundle_name=bundle_name,
                is_flush=is_flush,
                writer_set=writer_set,
            ),
        )

    ##########################
    ###### DATA LOGGING ######
    ##########################
    async def _log_data(self) -> None:
        """Trigger release of AsyncIO resources used for writing files.

        Polls data from each `Node` periodically or all at once.

        The poll period is set by `self._spec.stream_period_s`.
        When `self._rotation_period_s` is configured, files are rotated into
        time-bounded minifiles using ping-pong background pre-opening and
        asynchronous background finalization so data acquisition is not stalled.

        Will loop until `self._is_streaming` is False, and then
        will do one final fetch/log if `self._is_flush` is True.

        Assert `self._is_streaming` and deassert `self._is_flush` for streaming.
            To finish, deassert `self._is_streaming` to False and assert `self._is_flush`.

        Deassert `self._is_streaming` and assert `self._is_flush` to dump record.
            The thread will be inactive until terminated.
            User is responsible to provision sufficient memory.
        """
        last_log_time_mono: float | None = None
        # Set at the beginning of the iteration if `_is_flush` is externally modified to indicate cleanup and exit,
        #   to catch case where external command to flush happened while some of streamers already saved part of available data.
        is_flush_all_in_current_iteration = False
        is_cleanup_triggered = False

        chunk_deadline_mono: float | None = None
        preopen_lead_s: float = 0.0
        if self._rotation_period_s is not None:
            chunk_deadline_mono = time.monotonic() + self._rotation_period_s
            preopen_lead_s = min(
                self._rotation_period_s * 0.5,
                max(10.0, 1.5 * self._spec.stream_period_s),
            )

        while (self._is_streaming or self._is_flush) and not self._is_finished:
            if self._is_cleanup_event.is_set() and not is_cleanup_triggered:
                is_cleanup_triggered = True
                self.cleanup()

            # Wait until it is time to write new data, which is either:
            #  1. This is the first iteration.
            #  2. It has been at least `self._spec.stream_period_s` since the last write.
            #  3. The current rotated chunk has reached its rotation deadline.
            #  4. Periodic logging has been deactivated.
            while last_log_time_mono is not None and self._is_streaming:
                if self._is_cleanup_event.is_set() and not is_cleanup_triggered:
                    is_cleanup_triggered = True
                    self.cleanup()
                    break

                now_mono = time.monotonic()

                # Trigger background pre-opening of the next writer set before the rotation boundary.
                if (
                    self._rotation_period_s is not None
                    and chunk_deadline_mono is not None
                    and self._rotation_executor is not None
                    and self._active_writers is not None
                    and self._next_writer_future is None
                    and now_mono >= chunk_deadline_mono - preopen_lead_s
                ):
                    self._next_writer_future = self._rotation_executor.submit(
                        self._open_writer_set,
                        self._active_writers.chunk_index + 1,
                    )

                time_to_next_period = (
                    last_log_time_mono + self._spec.stream_period_s - now_mono
                )
                if (
                    self._rotation_period_s is not None
                    and chunk_deadline_mono is not None
                ):
                    time_to_rotation = chunk_deadline_mono - now_mono
                    if time_to_next_period <= 0 or time_to_rotation <= 0:
                        break
                    time_to_next_wake = min(time_to_next_period, time_to_rotation)
                    if self._next_writer_future is None:
                        time_to_preopen = (
                            chunk_deadline_mono - preopen_lead_s
                        ) - now_mono
                        if time_to_preopen > 0:
                            time_to_next_wake = min(time_to_next_wake, time_to_preopen)
                else:
                    if time_to_next_period <= 0:
                        break
                    time_to_next_wake = time_to_next_period

                # Will wake up periodically to check if the experiment had been ended.
                #   Will proceed only if time for next logging, rotation, pre-open, or exit.
                await asyncio.sleep(min(1.0, max(0.0, time_to_next_wake)))

            # If running `Storage` in dump mode, wait until `_is_flush` is set externally.
            if not self._is_streaming and not self._is_flush:
                continue

            # Update the last log time now, before the write actually starts.
            # This will keep the log period more consistent; otherwise, the amount
            #   of time it takes to perform the write would be added to the log period.
            #   This would compound over time, leading to longer delays and more data to write each time.
            #   This becomes more severe as the write duration increases (e.g. videos).
            last_log_time_mono = time.monotonic()
            # If the log should be flushed, record that it is happening during this iteration for ALL streamers.
            if self._is_flush:
                is_flush_all_in_current_iteration = True

            active_writers = self._active_writers
            tasks = []
            # Execute all data bundles writing concurrently against the same active writer set.
            if active_writers is not None:
                for node_name, container in self._data_containers.items():
                    container_info = container.get_info_all()
                    for bundle_name, bundle_info in container_info.bundles.items():
                        if bundle_name not in container_info.bundles_not_to_write:
                            tasks.append(
                                self._write_bundle(
                                    container=container,
                                    node_name=node_name,
                                    bundle_name=bundle_name,
                                    is_flush=is_flush_all_in_current_iteration,
                                    writer_set=active_writers,
                                )
                            )
            await asyncio.gather(*tasks)

            # Rotate atomically between bundle write iterations so every channel in a bundle
            # (e.g. HDF5 timestamps/metadata and MKV/WAV frames) keeps exact entry-count parity.
            if (
                self._rotation_period_s is not None
                and chunk_deadline_mono is not None
                and self._rotation_executor is not None
                and self._active_writers is not None
                and self._is_streaming
                and not is_flush_all_in_current_iteration
            ):
                now_mono = time.monotonic()
                if now_mono >= chunk_deadline_mono:
                    self._reap_closing_futures()
                    if self._next_writer_future is not None:
                        next_writers = await asyncio.wrap_future(
                            self._next_writer_future
                        )
                        self._next_writer_future = None
                    else:
                        next_writers = await asyncio.get_event_loop().run_in_executor(
                            self._rotation_executor,
                            self._open_writer_set,
                            self._active_writers.chunk_index + 1,
                        )
                    next_writers.start_time_s = get_time()
                    old_writers = self._active_writers
                    self._active_writers = next_writers

                    chunk_deadline_mono += self._rotation_period_s
                    if chunk_deadline_mono <= now_mono:
                        chunk_deadline_mono = now_mono + self._rotation_period_s

                    # Finalize and close the completed chunk in the background.
                    self._closing_futures.append(
                        self._rotation_executor.submit(
                            self._finalize_writer_set, old_writers
                        )
                    )
                elif (
                    self._next_writer_future is None
                    and now_mono >= chunk_deadline_mono - preopen_lead_s
                ):
                    self._next_writer_future = self._rotation_executor.submit(
                        self._open_writer_set,
                        self._active_writers.chunk_index + 1,
                    )

            # If stream-logging is disabled, but a final flush had been requested,
            #   record that the flush is complete so streaming can really stop now.
            # Note that it also checks whether the flush was configured to happen for all streamers during this iteration.
            #   Especially if a lot of data was being written (such as with video data),
            #   the `self._is_flush` flag may have been set sometime during the data writing.
            #   In that case, all streamers would not have known to flush data and some data may be omitted.
            # flushing_log set True when `self._is_flush` was set before any streamer saved its data chunk,
            #   to make sure nothing is left behind.
            if (
                (not self._is_streaming)
                and self._is_flush
                and is_flush_all_in_current_iteration
            ):
                self._is_finished = True

        self._session_end_mono = time.monotonic()

        # Finalize (log metadata + save and close) the currently active writer set.
        if self._active_writers is not None:
            try:
                self._finalize_writer_set(self._active_writers)
            except Exception as e:
                logger.bind(log_tag=self._log_tag).opt(exception=e).error(
                    "Error finalizing active files"
                )
            self._active_writers = None

        # Close and remove any pre-opened standby writer set that was never swapped in.
        if self._next_writer_future is not None:
            try:
                unused_writers = self._next_writer_future.result()
                self._discard_writer_set(unused_writers)
            finally:
                self._next_writer_future = None

        # Wait for all previously rotated chunks to finish finalizing/closing.
        for future in self._closing_futures:
            try:
                future.result()
            except Exception as e:
                logger.bind(log_tag=self._log_tag).opt(exception=e).error(
                    "Error finalizing rotated chunk"
                )
        self._closing_futures.clear()

        logger.bind(
            log_tag=self._log_tag,
            unfinalized_files=self._unfinalized_files,
        ).info(self.get_session_summary())

        # Close handles to the allocated shared memory for the `Streams`.
        for container in self._data_containers.values():
            container.close_all()

    def get_session_summary(self) -> str:
        """Format a human-readable session statistics summary across all rotated files."""
        duration_s = (
            max(
                0.0,
                (self._session_end_mono or time.monotonic()) - self._session_start_mono,
            )
            if self._session_start_mono is not None
            else 0.0
        )
        total_cs = max(0, round(duration_s * 100))
        cs = total_cs % 100
        total_s = total_cs // 100
        s = total_s % 60
        total_m = total_s // 60
        m = total_m % 60
        h = total_m // 60
        duration_str = f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"

        rows: list[tuple[str, str]] = [("Session Duration:", duration_str)]
        total_overflows = 0

        for (node_name, bundle_name), total_samples in self._bundle_sample_counts.items():
            bundle_info = self._data_containers[node_name].get_info_all().bundles[
                bundle_name
            ]
            total_overflows += int(bundle_info.metadata.overflow_count.value)

            channels = list(bundle_info.channels.values())
            video_channel = next((c for c in channels if c.is_video), None)
            audio_channel = next((c for c in channels if c.is_audio), None)
            ref_channel = video_channel or audio_channel or (channels[0] if channels else None)

            is_video = video_channel is not None
            kind = "Frames" if is_video else "Samples"
            unit = "FPS" if is_video else "Hz"

            rated_hz = (
                float(ref_channel.sampling_rate_hz) if ref_channel is not None else 0.0
            )
            rated_str = (
                f"{int(rated_hz)}" if rated_hz.is_integer() else f"{rated_hz:.2f}"
            )
            actual_hz = (total_samples / duration_s) if duration_s > 0 else 0.0

            label = f"Total {kind} ({bundle_name}):"
            value = (
                f"{total_samples:,} "
                f"(Rated: {rated_str} {unit} | Actual: {actual_hz:.2f} {unit})"
            )
            rows.append((label, value))

        unfinalized = self._unfinalized_files
        if unfinalized > 0:
            status_str = f"ERROR ({unfinalized} file(s) failed to finalize)"
        elif total_overflows > 0:
            status_str = (
                f"WARNING (Files finalized with {total_overflows:,} buffer overflow(s))"
            )
        else:
            status_str = "SUCCESS (Files cleanly finalized)"

        rows.extend(
            [
                ("Buffer Overflows:", f"{total_overflows:,}"),
                ("Unfinalized Files:", f"{unfinalized}"),
                ("Status:", status_str),
                ("Output Location:", self._spec.log_dir),
            ]
        )

        label_width = max(23, max(len(label) + 1 for label, _ in rows))
        banner = "=" * 60
        lines = [
            banner,
            "HERMES TRIAL SESSION SUMMARY".center(60),
            banner,
            *[f"{label.ljust(label_width)}{value}" for label, value in rows],
            banner,
        ]
        return "\n".join(lines)
