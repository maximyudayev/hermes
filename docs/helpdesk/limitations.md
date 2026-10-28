# Current Limitations

While HERMES is designed for high performance, there are structural limitations and platform dependencies that users must be aware of when designing their experiments.

---

## 1. Network Saturated Bandwidth & Wireless Packet Drops
Streaming high-frequency, real-time data (e.g., physiological signals at >500 Hz or high-definition camera feeds) over wireless networks (Wi-Fi/Bluetooth) is subject to network jitter and packet loss.

*   **Wireless Limits**: Wi-Fi networks can experience latency spikes that cause ZeroMQ socket queues to fill up, potentially leading to dropped packets.
*   **Mitigation**: For distributed wireless setups, use chunk-based data transmission or reduce video resolutions and frame rates. For critical laboratory sessions, **wired gigabit ethernet connections** are strongly recommended.

---

## 2. Resource Constraints on Edge Hosts
Running multiple sensor nodes, real-time deep learning inference, and asynchronous video encoding simultaneously can saturate the CPU and memory of low-power edge devices (e.g., Raspberry Pi 4/5, NVIDIA Jetson Nano).

*   **FFmpeg Encoding Bottlenecks**: Asynchronous video encoding is CPU-intensive. Running CPU-based video compression on low-power hosts will cause frames to drop.
*   **Mitigation**: Offload video encoding to hardware acceleration (e.g., NVIDIA NVENC or Jetson hardware encoders) by specifying the correct codec YAML config, or stream raw frames over the network and write them to disk on a more powerful central Edge Server.

---

## 3. Local Firewalls and Port Restrictions
HERMES relies on fixed port bindings to coordinate startup barriers and relay data streams. By default, it uses the following macro-defined ports:
*   `5555` (Frontend XPUB)
*   `5556` (Backend XSUB)
*   `5557` (Sync Host router)
*   `5558` (Sync Remote router)
*   `5559` (Kill signal)

If local OS firewalls or network switch policies block these TCP ports, the synchronization phase will hang indefinitely.

---

## 4. Headless Execution & Terminal Spawning
To make debugging easier, when the Master Broker spawns Slave Brokers on remote devices via SSH, it attempts to launch them inside an active, visible terminal window:
*   **Windows**: Spawns remote sessions in a new interactive `cmd` console window.
*   **Linux**: Attempts to launch remote sessions inside a `gnome-terminal` console.

!!! warning "Headless Linux Requirement"
    Because Linux spawning defaults to `gnome-terminal`, it requires a graphical desktop session (X11/Wayland) to be running on the slave device. Spawning will fail if the slave host is operating in a pure headless mode. To run on headless Linux slaves, users must override the command script or launch the slave broker manually via terminal commands.
