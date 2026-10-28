# Fault Tolerance & Fail-Safe Architecture

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Systems Engineering</span>
  <span class="role-pill role-pill-safety">Fault Tolerance</span>
</div>

## Resilient Real-Time Design for Imperfect Hardware

In human-subject studies and mobile robotics, hardware failures, radio packet loss, and power disconnects are inevitable. Rather than assuming a perfect environment, **HERMES treats fault occurrence as a normal operating condition**.

---

## 1. Network Disconnection & Auto-Healing

When a patient wearing wireless sensors moves out of Wi-Fi range or RF packet interference spikes:

```mermaid
stateDiagram-v2
    [*] --> Connected: Initial ZeroMQ Handshake
    Connected --> TransientDrop: Packet Loss / Out-of-Range
    TransientDrop --> LocalAutonomous: Continue Local Recording to SSD
    LocalAutonomous --> Reconnecting: Beacon Detected
    Reconnecting --> Connected: Resynchronize Streams
```

### Auto-Healing Mechanics:
1. **Local Autonomous Persistence**: The Slave Broker and local sensor nodes do not panic or abort. The sensor handler continues acquiring data, and the local storage process continues committing chunks to the wearable host's local SSD.
2. **Non-Blocking Network Buffer**: ZeroMQ sockets enter an asynchronous reconnect state. Dropped telemetry packets over the wireless link do **not** block the high-frequency local shared memory loops.
3. **Seamless Resynchronization**: As soon as RF connection is restored, the master and slave automatically resume cross-host heartbeats and stream relaying without requiring an experiment restart.

---

## 2. Hard Crash Resilience & Bounded Loss

If an individual process experiences an unhandled exception, is terminated by an out-of-memory (OOM) killer, or suffers an abrupt power cut:

$$\text{Max Data Loss} \le T_{\text{flush}} = 2.0\text{ to }5.0\,\text{seconds}$$

* Because data in the shared memory circular buffer is flushed to disk incrementally every $T_{\text{flush}}$ seconds, all previously written HDF5 chunks and MKV video segments are already flushed to non-volatile storage.
* Symmetrical bundle truncation ensures that the last committed sample in the HDF5 file has an identical timestamp across all channels, preventing misalignment.

---

## 3. Post-Hoc Data Recovery Engine

Abrupt termination can leave HDF5 files or MP4 video containers with unfinalized headers (missing superblock metadata or `moov` index atoms). HERMES includes automated command-line recovery utilities:

```bash
# Salvage an unfinalized HDF5 recording
hermes-cli recover-h5 ./data/aborted_trial/telemetry.h5

# Rebuild an unclosed MP4/MKV video container
hermes-cli recover-video ./data/aborted_trial/gait_cam.mp4
```

### How the Recovery Utilities Work:
* **HDF5 Scanner**: Bypasses the corrupted root tree, performs a byte-level heuristic scan for raw HDF5 dataset chunks, reconstructs chunk B-trees and attribute headers, and writes a clean, valid file.
* **Video Bitstream Re-wrapper**: Uses the internal FFmpeg backend to parse raw H.264/MJPEG bitstream NAL units, cross-references frame counts with the sensor timestamp logs (`toa_s`), and rewrites a fully indexed container without re-encoding or compression degradation.

---

## 4. Emergency Stop (E-Stop) via CLI Nodes

For active wearable robotics and closed-loop stimulators, HERMES provides dedicated safety nodes:

```mermaid
flowchart LR
    Clinician["Clinician Hits ESC / Clicker"] --> EStopNode["Safety / E-Stop Node\n(hermes.nodes.CLIController)"]
    EStopNode -->|High-Priority ZMQ Kill Port :5558| Master["Master Broker FSM"]
    Master -->|Broadcast CMD_EMERGENCY_DISARM| Pipeline["Actuator Control Pipeline\n(Zero Torque Command)"]
    Master -->|Maintain Logging| Storage["Storage Nodes (Keep Recording)"]
```

* **Dedicated Out-of-Band Port**: Emergency disarm commands travel over `PORT_KILL` (`5558`), bypassing any queued telemetry traffic on the standard data sockets.
* **Sub-5ms Reaction Time**: Actuator pipelines receive the disarm interrupt within milliseconds, instantly cutting motor current or setting passive impedance mode while preserving continuous data recording.
