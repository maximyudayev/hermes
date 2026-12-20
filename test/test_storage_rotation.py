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
# ############

import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
import wave
from multiprocessing import Event

import h5py
import numpy as np

from hermes.base.data_container import DataContainer
from hermes.base.storage.storage import Storage
from hermes.utils.time_utils import get_time, parse_duration_s
from hermes.utils.types import (
    AudioFormatEnum,
    LoggingSpec,
    VideoCodec,
    VideoFormatEnum,
)


class _TestMultiModalContainer(DataContainer):
    """Test DataContainer with sensor, video, and audio bundles."""

    def __init__(
        self,
        include_video: bool = True,
        include_audio: bool = True,
        buf_len: int = 500,
    ) -> None:
        super().__init__()
        self.add_channel(
            bundle_name="imu",
            channel_name="toa_s",
            data_type="float64",
            sample_size=[1],
            buf_len=buf_len,
            sampling_rate_hz=20.0,
        )
        self.add_channel(
            bundle_name="imu",
            channel_name="seq",
            data_type="int64",
            sample_size=[1],
            buf_len=buf_len,
            sampling_rate_hz=20.0,
        )
        if include_video:
            self.add_channel(
                bundle_name="cam",
                channel_name="toa_s",
                data_type="float64",
                sample_size=[1],
                buf_len=buf_len,
                sampling_rate_hz=10.0,
            )
            self.add_channel(
                bundle_name="cam",
                channel_name="frame_id",
                data_type="int64",
                sample_size=[1],
                buf_len=buf_len,
                sampling_rate_hz=10.0,
            )
            self.add_channel(
                bundle_name="cam",
                channel_name="frame",
                data_type="uint8",
                sample_size=[16, 16, 3],
                buf_len=buf_len,
                sampling_rate_hz=10.0,
                is_video=True,
                video_format=VideoFormatEnum.BGR,
            )
        if include_audio:
            self.add_channel(
                bundle_name="mic",
                channel_name="toa_s",
                data_type="float64",
                sample_size=[1],
                buf_len=buf_len,
                sampling_rate_hz=1600.0,
            )
            self.add_channel(
                bundle_name="mic",
                channel_name="chunk_id",
                data_type="int64",
                sample_size=[1],
                buf_len=buf_len,
                sampling_rate_hz=1600.0,
            )
            self.add_channel(
                bundle_name="mic",
                channel_name="audio",
                data_type="int16",
                sample_size=[160],
                buf_len=buf_len,
                sampling_rate_hz=1600.0,
                is_audio=True,
                audio_format=AudioFormatEnum.PCM_S16LE,
                num_audio_channels=1,
            )


def _count_mkv_frames(filepath: str) -> int:
    """Count exact video frames in an MKV file using ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_read_frames",
            "-of",
            "default=nokey=1:noprint_wrappers=1",
            filepath,
        ],
        text=True,
    ).strip()
    return int(out)


class TestDurationParsing(unittest.TestCase):
    def test_valid_duration_formats(self) -> None:
        self.assertEqual(parse_duration_s("10:00"), 600)
        self.assertEqual(parse_duration_s("01:30:00"), 5400)
        self.assertEqual(parse_duration_s("00:05:30"), 330)
        self.assertEqual(parse_duration_s("45"), 45)
        self.assertEqual(parse_duration_s(" 02:15 "), 135)
        # Numeric values (including YAML 1.1 unquoted sexagesimal ints)
        self.assertEqual(parse_duration_s(600), 600)

    def test_invalid_duration_formats(self) -> None:
        for bad in [
            "",
            "   ",
            "00:00",
            "0:00:00",
            "-10:00",
            "10:-05",
            "1:2:3:4",
            "ten:minutes",
            0,
            -60,
            True,
            False,
            float("nan"),
            float("inf"),
            "nan",
        ]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_duration_s(bad)  # type: ignore[arg-type]

    def test_logging_spec_validates_rotation_period(self) -> None:
        spec = LoggingSpec(
            log_dir=".",
            experiment={"project": "test"},
            log_time_s=0.0,
            rotation_period="10:00",
        )
        self.assertEqual(spec.rotation_period, "10:00")

        with self.assertRaises(ValueError):
            LoggingSpec(
                log_dir=".",
                experiment={"project": "test"},
                log_time_s=0.0,
                rotation_period="invalid",
            )


class TestStorageRotation(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.mkdtemp(prefix="hermes_storage_rot_")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_no_rotation_backwards_compatible(self) -> None:
        container = _TestMultiModalContainer(include_video=False, include_audio=False)
        cleanup_event = Event()
        try:
            spec = LoggingSpec(
                log_dir=self.tmp_dir,
                experiment={"project": "test"},
                log_time_s=get_time(),
                stream_period_s=0.2,
                rotation_period=None,
                stream_hdf5=True,
                is_quiet=True,
            )
            storage = Storage(
                log_tag="sensor",
                spec=spec,
                data_containers={"node0": container.get_info_all()},
                is_cleanup_event=cleanup_event,
            )
            t = threading.Thread(target=storage, daemon=True)
            t.start()

            total = 25
            for i in range(total):
                now = get_time()
                container.push(
                    now,
                    {
                        "imu": {
                            "toa_s": np.array([[now]], dtype=np.float64),
                            "seq": np.array([[i]], dtype=np.int64),
                        }
                    },
                )
                time.sleep(0.02)

            cleanup_event.set()
            t.join(timeout=10.0)
            self.assertFalse(t.is_alive())

            files = sorted(f for f in os.listdir(self.tmp_dir) if f != "log")
            self.assertEqual(files, ["sensor.hdf5"])
            with h5py.File(os.path.join(self.tmp_dir, "sensor.hdf5"), "r") as f:
                seqs = f["node0/imu/seq"][:].squeeze()
                np.testing.assert_array_equal(seqs, np.arange(total, dtype=np.int64))
                self.assertNotIn("ChunkIndex", f["/"].attrs)
        finally:
            container.close_all()
            container.unlink_all()

    @unittest.skipIf(
        shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
        "ffmpeg/ffprobe required for multimedia rotation parity test",
    )
    def test_multimodal_rotation_hdf5_mkv_wav_parity_and_ping_pong(self) -> None:
        container = _TestMultiModalContainer(
            include_video=True, include_audio=True, buf_len=500
        )
        cleanup_event = Event()
        try:
            spec = LoggingSpec(
                log_dir=self.tmp_dir,
                experiment={"project": "rot_test"},
                log_time_s=get_time(),
                stream_period_s=0.25,
                rotation_period="00:01",
                stream_hdf5=True,
                stream_video=True,
                stream_audio=True,
                video_codec=VideoCodec(
                    codec_name="libx264",
                    pix_format="yuv420p",
                    num_cpu=1,
                    input_options={},
                    output_options={"preset": "ultrafast"},
                ),
                is_quiet=True,
            )
            storage = Storage(
                log_tag="rec",
                spec=spec,
                data_containers={"node0": container.get_info_all()},
                is_cleanup_event=cleanup_event,
            )

            # Instrument _open_writer_set to verify ping-pong background pre-opening.
            open_events: list[tuple[int, int, float]] = []
            orig_open = storage._open_writer_set

            def tracked_open(chunk_index: int):
                open_events.append(
                    (chunk_index, threading.get_ident(), time.monotonic())
                )
                return orig_open(chunk_index)

            storage._open_writer_set = tracked_open  # type: ignore[method-assign]

            storage_thread_id: list[int] = []

            def run_storage() -> None:
                storage_thread_id.append(threading.get_ident())
                storage()

            t = threading.Thread(target=run_storage, daemon=True)
            t.start()

            # Wait briefly for chunk 0 to open and streaming loop to start.
            deadline = time.monotonic() + 5.0
            while not open_events and time.monotonic() < deadline:
                time.sleep(0.01)

            imu_pushed = 0
            cam_pushed = 0
            mic_pushed = 0

            # Stream continuously for ~2.6s across at least 2 rotations (3 chunks: 000, 001, 002).
            start = time.monotonic()
            while time.monotonic() - start < 2.6:
                now = get_time()
                frame = np.full((16, 16, 3), cam_pushed % 256, dtype=np.uint8)
                audio_chunk = np.full((1, 160), mic_pushed % 1000, dtype=np.int16)
                container.push(
                    now,
                    {
                        "imu": {
                            "toa_s": np.array([[now]], dtype=np.float64),
                            "seq": np.array([[imu_pushed]], dtype=np.int64),
                        },
                        "cam": {
                            "toa_s": np.array([[now]], dtype=np.float64),
                            "frame_id": np.array([[cam_pushed]], dtype=np.int64),
                            "frame": frame[None, ...],
                        },
                        "mic": {
                            "toa_s": np.array([[now]], dtype=np.float64),
                            "chunk_id": np.array([[mic_pushed]], dtype=np.int64),
                            "audio": audio_chunk,
                        },
                    },
                )
                imu_pushed += 1
                cam_pushed += 1
                mic_pushed += 1
                time.sleep(0.05)

            cleanup_event.set()
            t.join(timeout=20.0)
            self.assertFalse(t.is_alive(), "Storage thread did not exit cleanly")

            # Verify ping-pong pre-opening happened on background thread (not main storage thread).
            self.assertGreaterEqual(len(open_events), 3)
            main_tid = storage_thread_id[0]
            self.assertEqual(open_events[0][0], 0)
            self.assertEqual(open_events[0][1], main_tid)
            for chunk_idx, tid, _ in open_events[1:]:
                self.assertNotEqual(
                    tid,
                    main_tid,
                    f"Chunk {chunk_idx} should be pre-opened on a background thread",
                )

            # Verify rotated file sets on disk (no orphaned standby files).
            all_files = sorted(os.listdir(self.tmp_dir))
            hdf5_files = sorted(f for f in all_files if f.endswith(".hdf5"))
            mkv_files = sorted(f for f in all_files if f.endswith(".mkv"))
            wav_files = sorted(f for f in all_files if f.endswith(".wav"))

            self.assertGreaterEqual(len(hdf5_files), 3)
            self.assertEqual(len(hdf5_files), len(mkv_files))
            self.assertEqual(len(hdf5_files), len(wav_files))

            all_imu_seqs = []
            all_cam_ids = []
            all_mic_ids = []

            for idx in range(len(hdf5_files)):
                expected_h5 = f"rec_{idx}.hdf5"
                expected_mkv = f"rec_cam_{idx}.mkv"
                expected_wav = f"rec_mic_{idx}.wav"
                self.assertEqual(hdf5_files[idx], expected_h5)
                self.assertEqual(mkv_files[idx], expected_mkv)
                self.assertEqual(wav_files[idx], expected_wav)

                h5_path = os.path.join(self.tmp_dir, expected_h5)
                mkv_path = os.path.join(self.tmp_dir, expected_mkv)
                wav_path = os.path.join(self.tmp_dir, expected_wav)

                with h5py.File(h5_path, "r") as f:
                    self.assertEqual(f["/"].attrs["ChunkIndex"], str(idx))
                    self.assertEqual(f["/"].attrs["RotationPeriod"], "00:01")

                    imu_seq = f["node0/imu/seq"][:].reshape(-1)
                    cam_ids = f["node0/cam/frame_id"][:].reshape(-1)
                    mic_ids = f["node0/mic/chunk_id"][:].reshape(-1)

                    all_imu_seqs.append(imu_seq)
                    all_cam_ids.append(cam_ids)
                    all_mic_ids.append(mic_ids)

                    # Requirement 1: exact entry-count parity between HDF5 and MKV/WAV.
                    mkv_frame_count = _count_mkv_frames(mkv_path)
                    self.assertEqual(
                        len(cam_ids),
                        mkv_frame_count,
                        f"Chunk {idx}: HDF5 cam entries ({len(cam_ids)}) != MKV frames ({mkv_frame_count})",
                    )

                    with wave.open(wav_path, "rb") as wf:
                        wav_frames = wf.getnframes()
                    self.assertEqual(
                        len(mic_ids) * 160,
                        wav_frames,
                        f"Chunk {idx}: HDF5 mic entries*160 ({len(mic_ids) * 160}) != WAV frames ({wav_frames})",
                    )

            # Verify zero sample drop across all rotated chunks.
            np.testing.assert_array_equal(
                np.concatenate(all_imu_seqs), np.arange(imu_pushed, dtype=np.int64)
            )
            np.testing.assert_array_equal(
                np.concatenate(all_cam_ids), np.arange(cam_pushed, dtype=np.int64)
            )
            np.testing.assert_array_equal(
                np.concatenate(all_mic_ids), np.arange(mic_pushed, dtype=np.int64)
            )

            # Verify session summary reflects total counts across all rotated files.
            summary = storage.get_session_summary()
            self.assertIn("HERMES TRIAL SESSION SUMMARY", summary)
            self.assertIn("Session Duration:", summary)
            self.assertRegex(
                summary,
                rf"Total Samples \(imu\):\s+{imu_pushed:,} \(Rated: 20 Hz \| Actual:",
            )
            self.assertRegex(
                summary,
                rf"Total Frames \(cam\):\s+{cam_pushed:,} \(Rated: 10 FPS \| Actual:",
            )
            self.assertRegex(
                summary,
                rf"Total Samples \(mic\):\s+{mic_pushed:,} \(Rated: 1600 Hz \| Actual:",
            )
            self.assertRegex(summary, r"Buffer Overflows:\s+0")
            self.assertRegex(summary, r"Unfinalized Files:\s+0")
            self.assertRegex(summary, r"Status:\s+SUCCESS \(Files cleanly finalized\)")
            self.assertRegex(
                summary, rf"Output Location:\s+{re.escape(self.tmp_dir)}"
            )
        finally:
            container.close_all()
            container.unlink_all()

    def test_session_summary_reports_buffer_overflows(self) -> None:
        container = _TestMultiModalContainer(
            include_video=False, include_audio=False, buf_len=4
        )
        cleanup_event = Event()
        try:
            spec = LoggingSpec(
                log_dir=self.tmp_dir,
                experiment={"project": "overflow_test"},
                log_time_s=get_time(),
                stream_period_s=0.2,
                rotation_period=None,
                stream_hdf5=True,
                is_quiet=True,
            )
            storage = Storage(
                log_tag="ovf",
                spec=spec,
                data_containers={"node0": container.get_info_all()},
                is_cleanup_event=cleanup_event,
            )

            # Push 10 samples at once into a buf_len=4 circular buffer (free_space=3 -> 7 overflows).
            now = get_time()
            container.push(
                now,
                {
                    "imu": {
                        "toa_s": np.full((10, 1), now, dtype=np.float64),
                        "seq": np.arange(10, dtype=np.int64)[:, None],
                    }
                },
            )

            t = threading.Thread(target=storage, daemon=True)
            t.start()
            time.sleep(0.1)
            cleanup_event.set()
            t.join(timeout=10.0)
            self.assertFalse(t.is_alive())

            summary = storage.get_session_summary()
            self.assertIn("Total Samples (imu):", summary)
            self.assertIn("3 (Rated: 20 Hz | Actual:", summary)
            self.assertIn("Buffer Overflows:", summary)
            self.assertIn("WARNING (Files finalized with", summary)
            self.assertNotIn("Buffer Overflows:             0", summary)
        finally:
            container.close_all()
            container.unlink_all()

    def test_unused_preopened_standby_discarded_on_early_stop(self) -> None:
        container = _TestMultiModalContainer(include_video=False, include_audio=False)
        cleanup_event = Event()
        try:
            spec = LoggingSpec(
                log_dir=self.tmp_dir,
                experiment={"project": "early_stop"},
                log_time_s=get_time(),
                stream_period_s=0.2,
                rotation_period="00:02",
                stream_hdf5=True,
                is_quiet=True,
            )
            storage = Storage(
                log_tag="early",
                spec=spec,
                data_containers={"node0": container.get_info_all()},
                is_cleanup_event=cleanup_event,
            )

            preopened = threading.Event()
            orig_open = storage._open_writer_set

            def tracked_open(chunk_index: int):
                ws = orig_open(chunk_index)
                if chunk_index == 1:
                    preopened.set()
                return ws

            storage._open_writer_set = tracked_open  # type: ignore[method-assign]

            t = threading.Thread(target=storage, daemon=True)
            t.start()

            # Push data until chunk 1 has been pre-opened (around t=1.0s), then stop BEFORE t=2.0s.
            i = 0
            while not preopened.is_set() and i < 100:
                now = get_time()
                container.push(
                    now,
                    {
                        "imu": {
                            "toa_s": np.array([[now]], dtype=np.float64),
                            "seq": np.array([[i]], dtype=np.int64),
                        }
                    },
                )
                i += 1
                time.sleep(0.05)

            self.assertTrue(
                preopened.is_set(),
                "Chunk 1 should have been pre-opened before rotation deadline",
            )
            cleanup_event.set()
            t.join(timeout=10.0)
            self.assertFalse(t.is_alive())

            # Only chunk 000 should remain on disk; pre-opened chunk 001 must have been discarded.
            files = sorted(f for f in os.listdir(self.tmp_dir) if f != "log")
            self.assertEqual(files, ["early_0.hdf5"])
            with h5py.File(os.path.join(self.tmp_dir, "early_0.hdf5"), "r") as f:
                seqs = f["node0/imu/seq"][:].reshape(-1)
                np.testing.assert_array_equal(seqs, np.arange(i, dtype=np.int64))
        finally:
            container.close_all()
            container.unlink_all()


if __name__ == "__main__":
    unittest.main()
