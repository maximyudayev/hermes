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

import atexit
import os
import re
import sys
from pathlib import Path
from typing import Optional, Union
import orjson
from loguru import logger
from enum import Enum

from hermes.utils.time_utils import get_time_str
try:
    from importlib.metadata import PackageNotFoundError, version
except ImportError:
    # pyrefly: ignore [missing-import]
    from importlib_metadata import PackageNotFoundError, version
try:
    _HERMES_VERSION = version("pysio-hermes")
except PackageNotFoundError:
    _HERMES_VERSION = "NA"


_INVALID_FILENAME_CHARS = re.compile(r"[^A-Za-z0-9._-]+")
_CONSOLE_FORMAT = (
    "<green>{time:HH:mm:ss.SSSSSS}</green> | "
    "<level>{level: <7}</level> | "
    "<cyan>{extra[node_id]}</cyan> | "
    "{message}"
)
_FILE_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss.SSSSSS Z} | "
    "{level: <8} | "
    "{name}:{function}:{line} - {message}"
)
LOG_LEVEL_ENV_VAR = "HERMES_LOG_LEVEL"

class LogLevelEnum(Enum):
    TRACE = "TRACE"
    DEBUG = "DEBUG"
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


_configured_handler_ids: list[int] = []
_file_handler_id: Optional[int] = None
_excepthook_installed: bool = False
_atexit_registered: bool = False


def _sanitize_node_id(node_id: str) -> str:
    """Convert a node identifier into a filesystem-safe stem."""
    sanitized = _INVALID_FILENAME_CHARS.sub("_", node_id).strip("._")
    return sanitized or "hermes"


def _handle_uncaught_exception(exc_type, exc_value, exc_traceback) -> None:
    """Log uncaught exceptions as structured CRITICAL records before exit."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    logger.opt(exception=(exc_type, exc_value, exc_traceback)).critical(
        "Uncaught exception caused process termination"
    )
    logger.complete()
    sys.__excepthook__(exc_type, exc_value, exc_traceback)


def configure_process_logger(
    log_dir: Optional[Union[str, os.PathLike]],
    node_id: str,
    host_ip: str = "",
    file_level: str = "TRACE",
    console_level: Optional[str] = None,
    enable_console: bool = True,
) -> Optional[Path]:
    """Configure per-process crash-resilient structured logging with Loguru.

    Each spawned process writes directly to its own JSON Lines file in
    `<log_dir>/log` tagged by `node_id` with zero cross-process IPC.

    Args:
        log_dir (str | os.PathLike | None): Experiment output directory. When
            `None`, only the console sink is configured.
        node_id (str): Logical identifier for the current process (e.g. node ID,
            `broker_<ip>`, or `<tag>_storage`).
        host_ip (str, optional): Host IP address bound to every log record.
            Defaults to `""`.
        file_level (str, optional): Minimum severity written to the JSONL file.
            Defaults to `"TRACE"` (all levels).
        console_level (str | None, optional): Minimum severity written to
            `stderr`. When `None`, reads `HERMES_LOG_LEVEL` from the environment
            and falls back to `"INFO"`.
        enable_console (bool, optional): Whether to attach a `stderr` sink.
            Defaults to `True`.

    Returns:
        Optional[Path]: Path to the created JSONL log file, or `None` if
        `log_dir` was not provided.
    """
    global _file_handler_id, _excepthook_installed, _atexit_registered

    resolved_console_level = (
        console_level or os.environ.get(LOG_LEVEL_ENV_VAR, "INFO")
    ).upper()

    logger.remove()
    _configured_handler_ids.clear()
    _file_handler_id = None

    logger.configure(extra={"node_id": node_id, "host_ip": host_ip})

    if enable_console:
        _configured_handler_ids.append(
            logger.add(
                sys.stderr,
                level=resolved_console_level,
                format=_CONSOLE_FORMAT,
                enqueue=True,
                backtrace=True,
                diagnose=False,
                catch=True,
            )
        )

    log_path: Optional[Path] = None
    if log_dir is not None:
        out_dir = Path(log_dir) / "log"
        out_dir.mkdir(parents=True, exist_ok=True)
        log_path = out_dir / f"{_sanitize_node_id(node_id)}.jsonl"
        _file_handler_id = logger.add(
            str(log_path),
            level=file_level,
            format=_FILE_FORMAT,
            serialize=True,
            enqueue=True,
            backtrace=True,
            diagnose=False,
            catch=True,
        )
        _configured_handler_ids.append(_file_handler_id)

    if not _excepthook_installed:
        sys.excepthook = _handle_uncaught_exception
        _excepthook_installed = True

    if not _atexit_registered:
        atexit.register(logger.complete)
        _atexit_registered = True

    return log_path


def get_logger(node_id: Optional[str] = None, **extra):
    """Return the shared Loguru logger, optionally bound with extra context."""
    bound = logger.bind(**extra) if extra else logger
    if node_id is not None:
        bound = bound.bind(node_id=node_id)
    return bound


def merge_jsonl_logs(
    log_dir: Union[str, os.PathLike],
    output_name: Optional[str] = None,
    remove_sources: bool = True,
    log_time_s: float = None,
    hermes_version: Optional[str] = None,
) -> Optional[Path]:
    """Merge per-process JSONL log files in `<log_dir>/log` sorted by timestamp.

    Reads every `*.jsonl` file in `<log_dir>/log` (excluding `output_name`),
    orders records by Loguru's `record.time.timestamp` (breaking ties by source
    filename and line index), and writes the unified stream to
    `<log_dir>/log/<output_name>`. Malformed or truncated lines (e.g. from a
    hard-killed process) are skipped so the merge itself never fails.

    Args:
        log_dir (str | os.PathLike): Experiment output directory containing `log/`.
        output_name (str | None, optional): Filename for the merged JSONL output.
            When `None`, defaults to `log_<datetime>_<hermesversion>.jsonl`.
        remove_sources (bool, optional): Whether to delete individual source
            `.jsonl` files after writing the merged file. Defaults to `True`.
        log_time_s (float | None, optional): Unix timestamp used for `<datetime>`
            when `output_name` is `None`. Defaults to the current local time.
        hermes_version (str | None, optional): Version string used for
            `<hermesversion>` when `output_name` is `None`. Defaults to the
            installed `pysio-hermes` package version.

    Returns:
        Optional[Path]: Path to the merged JSONL file, or `None` if `<log_dir>/log`
        does not exist or contains no source `.jsonl` files.
    """
    global _file_handler_id

    logger.complete()

    if _file_handler_id is not None:
        try:
            logger.remove(_file_handler_id)
        except ValueError:
            pass
        if _file_handler_id in _configured_handler_ids:
            _configured_handler_ids.remove(_file_handler_id)
        _file_handler_id = None

    logs_subdir = Path(log_dir) / "log"
    if not logs_subdir.is_dir():
        return None

    if output_name is None:
        ver = hermes_version if hermes_version is not None else _HERMES_VERSION
        output_name = f"log_{get_time_str(log_time_s,'%Y%m%d_%H%M%S')}_{ver}.jsonl"

    output_path = logs_subdir / output_name
    source_files = sorted(
        p for p in logs_subdir.glob("*.jsonl") if p.resolve() != output_path.resolve()
    )
    if not source_files:
        return None

    entries: list[tuple[float, str, int, bytes]] = []
    skipped_lines = 0

    for src in source_files:
        with src.open("rb") as f:
            for line_idx, raw_line in enumerate(f):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    payload = orjson.loads(line)
                    ts = float(payload["record"]["time"]["timestamp"])
                except (orjson.JSONDecodeError, KeyError, TypeError, ValueError):
                    skipped_lines += 1
                    continue
                entries.append((ts, src.name, line_idx, line))

    entries.sort(key=lambda item: (item[0], item[1], item[2]))

    with output_path.open("wb") as out:
        for _, _, _, line in entries:
            out.write(line)
            out.write(b"\n")

    if remove_sources:
        for src in source_files:
            try:
                src.unlink()
            except OSError:
                pass

    if skipped_lines:
        logger.bind(
            output=str(output_path),
            merged_records=len(entries),
            skipped_lines=skipped_lines,
        ).warning("Merged JSONL logs with skipped malformed line(s)")
    else:
        logger.bind(
            output=str(output_path),
            source_files=len(source_files),
            merged_records=len(entries),
        ).info("Merged JSONL logs")
    logger.complete()

    return output_path
