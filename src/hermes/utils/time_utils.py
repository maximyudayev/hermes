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

import time as _time
import sys as _sys
from datetime import datetime, timezone
from typing import Callable
from dateutil import tz


def _select_system_time_ns() -> Callable[[], int]:
    if _sys.platform != "win32" or _sys.version_info >= (3, 13):
        return _time.time_ns

    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    precise_time = kernel32.GetSystemTimePreciseAsFileTime
    precise_time.argtypes = [ctypes.POINTER(wintypes.FILETIME)]
    precise_time.restype = None
    windows_to_unix_epoch_100ns = 116444736000000000

    def windows_time_ns() -> int:
        filetime = wintypes.FILETIME()
        precise_time(ctypes.byref(filetime))
        ticks = (filetime.dwHighDateTime << 32) | filetime.dwLowDateTime
        return (ticks - windows_to_unix_epoch_100ns) * 100

    return windows_time_ns


_system_time_ns = _select_system_time_ns()


def get_time() -> float:
    """Return current disciplined system time in Unix seconds.

    May jump forward or backward if the OS steps its clock. Use a monotonic
    clock separately for local duration measurements and scheduling.
    """
    return _system_time_ns() / 1_000_000_000


def get_time_str(time_s: float | None = None, format: str = "%Y-%m-%d_%H-%M-%S") -> str:
    """Gets a date string from seconds since epoch.

    Args:
        time_s (float, optional): Time since epoch to convert to the human-readable string. Defaults to the current system time.
        format (str, optional): Format to construct the date string. Default to `%Y-%m-%d_%H-%M-%S`.

    Returns:
        str: Formatted date string corresponding to the provided time since epoch.
    """
    if time_s is None:
        time_s = get_time()
    time_datetime = datetime.fromtimestamp(time_s)
    time_str = time_datetime.strftime(format)
    return time_str


def get_time_s_from_utc_time_no_date_str(
    time_utc_str: str,
    input_time_format: str = "%H:%M:%S.%f",
    date_utc_str: str | None = None,
    input_date_format: str = "%Y-%m-%d",
) -> float:
    """Gets local time in seconds since epoch from provided UTC time strings.

    Args:
        time_utc_str (str): UTC time string to convert to seconds.
        input_time_format (str, optional): Time string format of the provided time. Defaults to `%H:%M:%S.%f`.
        date_utc_str (str, optional): UTC date to convert to seconds. Defaults to `None`.
        input_date_format (str, optional): Date string format of the provided date. Defaults to `%Y-%m-%d`.

    Returns:
        float: Seconds count since epoch, corresponding to the provided UTC time strings.
    """
    from_zone = tz.tzutc()
    to_zone = tz.tzlocal()

    # Get the current UTC date if no date was provided.
    if date_utc_str is None:
        now_utc_datetime = datetime.now(timezone.utc)
        date_utc_str = now_utc_datetime.strftime(input_date_format)

    # Combine the date and time.
    utc_str = "%s %s" % (date_utc_str, time_utc_str)
    utc_datetime = datetime.strptime(
        utc_str, input_date_format + " " + input_time_format
    )

    # Convert to local time, then to seconds since epoch.
    utc_datetime = utc_datetime.replace(tzinfo=from_zone)
    local_datetime = utc_datetime.astimezone(to_zone)
    return local_datetime.timestamp()


def get_time_s_from_local_str(
    time_local_str: str,
    input_time_format: str = "%H:%M:%S.%f",
    date_local_str: str | None = None,
    input_date_format: str = "%Y-%m-%d",
) -> float:
    """Gets seconds since epoch from provided local time string.

    Args:
        time_local_str (str): local time string to convert to seconds.
        input_time_format (str, optional): Time string format of the provided time. Defaults to `%H:%M:%S.%f`.
        date_local_str (str, optional): local date string to convert to seconds. Defaults to `None`.
        input_date_format (str, optional): Date string format of the provided date. Defaults to `%Y-%m-%d`.

    Returns:
        float: Seconds count since epoch, corresponding to the provided local time strings.
    """
    # Get the current local date if no date was provided.
    if date_local_str is None:
        now_local_datetime = datetime.now()
        date_local_str = now_local_datetime.strftime(input_date_format)

    # Combine the date and time.
    local_str = "%s %s" % (date_local_str, time_local_str)
    local_datetime = datetime.strptime(
        local_str, input_date_format + " " + input_time_format
    )

    return local_datetime.timestamp()


def parse_duration_s(duration: str | int) -> int:
    """Parse a duration specification into positive seconds.

    Accepts strings in `"SS"`, `"MM:SS"`, or `"HH:MM:SS"` format,
    as well as positive numeric values in seconds.

    Args:
        duration (str | int): Duration string or numeric seconds.

    Returns:
        int: Duration in seconds (strictly positive).

    Raises:
        ValueError: If the format is invalid or the resulting duration is not positive.
    """
    if isinstance(duration, bool):
        raise ValueError("Duration must be a 'HH:MM:SS' string or an integer number of seconds.")

    elif isinstance(duration, int):
        if duration <= 0:
            raise ValueError(f"Duration must be a finite positive number, got {duration!r}")
        return duration

    elif isinstance(duration, str):
        cleaned = duration.strip()
    
        if not cleaned:
            raise ValueError("Duration string cannot be empty.")

        parts = cleaned.split(":")
        if len(parts) not in (1, 2, 3):
            raise ValueError(
                f"Invalid duration format {duration!r}. Expected 'SS', 'MM:SS', or 'HH:MM:SS'."
            )

        try:
            if len(parts) == 1:
                hours = 0
                minutes = 0
                seconds = int(parts[0])
            elif len(parts) == 2:
                hours = 0
                minutes = int(parts[0])
                seconds = int(parts[1])
            else:
                hours = int(parts[0])
                minutes = int(parts[1])
                seconds = int(parts[2])
        except ValueError as exc:
            raise ValueError(
                f"Invalid duration format {duration!r}. Expected numeric 'SS', 'MM:SS', or 'HH:MM:SS'."
            ) from exc

        if hours < 0 or minutes < 0 or seconds < 0:
            raise ValueError(f"Duration components must be non-negative, got {duration!r}")

        total_s = hours * 3600 + minutes * 60 + seconds
        if total_s <= 0:
            raise ValueError(f"Duration must be positive, got {duration!r}")
        return total_s

    else:
        raise ValueError(
            f"Duration must be a string (e.g. '10:00' or '01:00:00') or number, got {type(duration).__name__}"
        )
