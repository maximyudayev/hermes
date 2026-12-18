# Getting Started

!!! info
    The **Guide** section is under construction and is coming soon!

Follow this guide to install HERMES, set up network time synchronization, configure your devices, and launch your first experiment.

---

## 1. Installation

HERMES requires **Python 3.7 to 3.12+**. We recommend using `uv` or a standard virtual environment to manage dependencies.

### Core Installation
Create and activate a virtual environment, then install the core package:

=== "Windows"
    ```powershell
    python -m venv .venv
    .venv\Scripts\activate.ps1
    pip install pysio-hermes
    ```
=== "Linux"
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install pysio-hermes
    ```

### Extra Sensor Modules
To connect specific sensors or enable deep learning features, install the corresponding subpackages:
```bash
# Wrap PyTorch AI models
pip install pysio-hermes-torch

# pupil labs glasses integration
pip install pysio-hermes-pupillabs

# Basler industrial cameras integration
pip install pysio-hermes-basler
```

### FFmpeg Installation (Optional)
If your experiment collects or streams video or audio, **FFmpeg** must be installed and on your system path.

=== "Windows"
    1. Download the full release with shared libraries from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-full-shared.7z).
    2. Extract it to a folder (e.g., `C:\Program Files\ffmpeg`).
    3. Add the bin folder to your System PATH manually, or run in Admin CMD:
       ```cmd
       SETX PATH "%PATH%;C:\Program Files\ffmpeg\bin" /M
       ```
    4. Open a new terminal and verify with: `where ffmpeg`
=== "Linux"
    1. Install via your package manager:
       ```bash
       sudo apt-get update && sudo apt-get install -y ffmpeg
       ```
    2. Verify with: `which ffmpeg`

---

## 2. NTP Synchronization (Sub-Millisecond Alignment)

For experiments involving multiple distributed hosts (e.g., streaming IMUs from a wearable companion and motion capture from a separate laptop), **sub-millisecond data synchronization is mandatory**. All host clocks must sync to a local NTP time server.

!!! info "Local NTP Server Recommendation"
    Synchronization offsets should ideally be under **1 millisecond**. Under typical network loads, standard internet NTP pools can drift. Setting up a dedicated local NTP server on your router or one of your wired host machines is highly recommended.

### Linux (Chrony)
Configure Chrony to force immediate steps and sync to the local NTP server:
```bash
# Force clock sync step immediately
sudo chronyc makestep

# Check synchronization status
chronyc tracking

# Check peer list and time offset
chronyc sources -v
```

### Windows (Windows Time Service)
Configure the Windows Time Service (`w32tm`) to peer with your local NTP server:
```cmd
:: Set the NTP server IP address (e.g., 192.168.68.100) and flag it as reliable (0x9)
w32tm /config /manualpeerlist:"192.168.68.100,0x9" /syncfromflags:manual /reliable:YES /update

:: Restart the time service to apply configuration
net stop w32time && net start w32time

:: Force a resynchronization
w32tm /resync /force /nowait

:: Verify current time synchronization status
w32tm /query /peers
```

---

## 3. SSH Keys Setup (For Distributed Spawning)

For multi-host experiments, the Master Broker can automatically login, copy configs, and spawn Slave Brokers on remote devices via SSH.

To enable passwordless, automated spawning, exchange public SSH keys across all participating devices:
1.  **Generate a key pair** on the Master host:
    ```bash
    ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_hermes
    ```
2.  **Copy the public key** to all Slave hosts:
    ```bash
    ssh-copy-id -i ~/.ssh/id_ed25519_hermes.pub slave_user@slave_host_ip
    ```
3.  Ensure the Master can login to all Slaves without being prompted for a password:
    ```bash
    ssh -i ~/.ssh/id_ed25519_hermes slave_user@slave_host_ip
    ```

---

## 4. Configuration File Anatomy

HERMES runs based on YAML files detailing the network topology and the list of local nodes to execute.

Here is an annotated layout of a master configuration file (`examples/dummy_master.yml`):

```yaml
# Public IP of this machine on the LAN
host_ip: "192.168.68.100"
is_master_broker: True

# SSH connections to remote auxiliary hosts to spawn automatically
connections:
  - ssh_username: "pi"
    ssh_host_ip: "192.168.68.101"
    platform: "Linux"
    project_dir: "/home/pi/hermes"
    output_dir: "/home/pi/hermes/data"
    config_filepath: "examples/dummy_slave.yml"

# Network streaming specifications
remote_subscriber_ips: []
remote_publisher_ips: []
is_remote_kill: False

# Storage logging specs
logging_spec:
  stream_period_s: 10   # How often to flush memory to files (in seconds)
  is_quiet: True        # Keep logging output concise
  stream_hdf5: True     # Periodic flushing to HDF5 file
  stream_video: False   # No video streaming configured on this host
  dump_csv: False       # Disable writing to CSV

# Local Producer Nodes to initialize on this host
producer_specs:
  - package: "dummy"
    class: "DummyProducer"
    node_id: "imu_sensor"
    settings:
      sampling_rate_hz: 100
      payload_num_bytes: 64
      buf_len: 10000
```

---

## 5. Running the CLI

Once your configuration files are set up, run the system from the terminal:

```bash
hermes-cli -o C:\Path\To\Output\Directory -f examples/dummy_master.yml
```

### Options:
*   `-o, --out_dir`: Path to the local output directory on the current host. A subfolder with the experiment tags will be created.
*   `-f, --config_file`: Path to the YAML configuration file.
*   `-e, --experiment`: (Optional) Key-value pairs detailing metadata tags for directory creation (e.g., `subject=01 session=test`).
*   `-d, --duration`: (Optional) Automatically stop the experiment after N seconds. Only applied by the Master Broker.

### Runtime Controls:
To gracefully terminate the experiment and save all remaining data, type **`Q`** and press **`Enter`** in the Master Broker terminal.

!!! caution "Graceful Teardown"
    Avoid terminating the process abruptly using `Ctrl+C` if possible. Terminating abruptly can leave shared memory segments un-unlinked, causing memory leaks, and may corrupt open HDF5 files or leave FFmpeg video files unplayable.
