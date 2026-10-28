# Frequently Asked Questions (FAQ)

This page compiles solutions for common questions regarding time synchronization, version control, file recovery, and packaging.

---

## 1. Time Synchronization & NTP Queries

### How do I manually check NTP synchronization status on Linux?
Use `chrony` to inspect tracking metrics:
```bash
# Display clock offset and frequency drift relative to the NTP server
chronyc tracking

# List current synchronization sources
chronyc sources -v
```

### How do I check synchronization details on Windows?
Use the Windows Time Service CLI:
```cmd
# Query configuration details (check manual peer lists)
w32tm /query /configuration

# List current active NTP peers and their status
w32tm /query /peers
```

### How do I manually force clock synchronization?
=== "Windows"
    Run in an Administrator console:
    ```cmd
    w32tm /resync /force /nowait
    ```
=== "Linux"
    Run:
    ```bash
    sudo chronyc makestep
    ```

---

## 2. Managing Multiple SSH Keys (Git Version Control)

When deploying to shared target devices (e.g., Raspberry Pi, Jetson) used by multiple researchers, how can I push/pull from my personal GitHub repository without exposing my keys or clashing with other users' credentials?

1.  **Generate a user-specific SSH key** on the target device:
    ```bash
    ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_gh_userA
    ```
2.  **Add the key** to your GitHub account under SSH Keys.
3.  Modify or create the local **`~/.ssh/config`** file to define alias hosts mapping each key:
    ```text
    Host github-userA
        HostName github.com
        IdentityFile ~/.ssh/id_ed25519_gh_userA
        User git

    Host github-userB
        HostName github.com
        IdentityFile ~/.ssh/id_ed25519_gh_userB
        User git
    ```
4.  Update your Git remote URL in your project folder to use the alias Host instead of standard `github.com`:
    ```bash
    git remote set-url origin git@github-userA:maximyudayev/hermes.git
    ```

---

## 3. Video File Recovery after System Crash

If an experiment crashes, or the host loses power during logging, the output video file (`.mp4` / `.mkv`) may be corrupted (e.g., missing index tables/headers) and unplayable. How do I repair it?

You can recover it by piping the streams into a new container using FFmpeg's copy codec without re-encoding:
```bash
ffmpeg -i corrupted_video.mp4 -c copy fixed_video.mp4
```
This forces FFmpeg to rebuild the file headers and index metadata.

---

## 4. Python Package Release (For Developers)

How do I generate a changelog and publish updates to PyPI?

HERMES packages are built and managed using the `uv` toolchain.

1.  **Generate changelogs** since the last tag:
    ```bash
    # Update changelog using conventional commits style
    git-changelog --bump <new_version> -c angular -s :all:
    ```
2.  **Increment package version**:
    ```bash
    # Options: major, minor, patch
    uv version --bump patch
    ```
3.  **Build source and wheel archives**:
    ```bash
    uv build
    ```
4.  **Publish to PyPI**:
    ```bash
    uv publish --token <your_pypi_token>
    ```
