# Known Issues & Troubleshooting

This page documents common issues encountered during setup or runtime and instructions on how to resolve them.

---

## 1. Storage Crashes with "FFmpeg not installed" or "executable not found"
If you enable video or audio logging in your configuration (`stream_video: True`), but the storage process immediately crashes with a Python traceback containing `FileNotFoundError` or `ffmpeg` exceptions.

*   **Cause**: The Python `ffmpeg-python` wrapper cannot locate the compiled `ffmpeg` binaries in your system's PATH.
*   **Resolution**: 
    1. Verify that `ffmpeg` is installed by running `ffmpeg -version` in your shell.
    2. If it is not found, follow the installation instructions in [Getting Started](../firststeps/index.md#ffmpeg-installation-optional) and add the binaries to your system environment variables.
    3. Restart your terminal session so the Python process inherits the updated environment variables.

---

## 2. Shared Memory Leaks ("FileExistsError" / Orphaned Segments)
If an experiment crashes or is forced to shut down abruptly (e.g., via `Ctrl+C`), you may get `FileExistsError` when attempting to launch a new session, or notice that your system RAM remains occupied.

*   **Cause**: When Python terminates unexpectedly, the `shm_buffer.unlink()` call is bypassed, leaving orphaned shared memory segments in RAM.
*   **Resolution**:
    *   **Linux**: Check `/dev/shm/` for orphaned files and clear them:
        ```bash
        ls -l /dev/shm/
        # Remove segments containing 'psm_' or HERMES tags
        rm /dev/shm/psm_*
        ```
    *   **Windows**: Shared memory files are cleaned up automatically when all processes holding handles exit. If segments persist, restart your terminal or kill any orphaned Python background processes using:
        ```powershell
        Stop-Process -Name python -Force
        ```

---

## 3. Windows Time Service "Access is Denied"
When running `w32tm /resync` or updating manual peer lists, the command fails with `The following error occurred: Access is denied. (0x80070005)`.

*   **Cause**: Modifying system-wide clock configurations requires elevated permissions.
*   **Resolution**:
    *   You must run these commands inside an **Administrator Command Prompt** or **Administrator PowerShell** console. Right-click the application icon and select **Run as administrator**.
