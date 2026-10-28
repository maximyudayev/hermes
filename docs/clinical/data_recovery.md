# Data Recovery & Fail-Safe Architecture

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-safety">Data Integrity</span>
</div>

## Protecting Clinical Data from Real-World Hazards

In laboratory and hospital environments, unforeseen incidents happen:

- A patient steps on a power strip or kicks a power supply.
- A wireless companion computer runs out of battery mid-trial.
- A Wi-Fi router experiences temporary interference.

Traditional logging frameworks often leave files corrupted if the software does not exit cleanly. **HERMES was explicitly engineered with a fail-safe architecture to ensure that no trial session is wasted.**

---

## The HERMES Data Integrity Architecture

```mermaid
flowchart TD
    subgraph Ingestion ["Continuous Ingestion"]
        S["Sensors & Cameras"] -->|Zero-Copy Ring Buffers| RAM["Shared Memory RAM"]
    end

    subgraph PeriodicFlush ["Periodic Disk Commits (Every 2-5 Seconds)"]
        RAM -->|Chunk 1: 00:00 - 00:05| H5_1[("HDF5 Block 1 (Committed)")]
        RAM -->|Chunk 2: 00:05 - 00:10| H5_2[("HDF5 Block 2 (Committed)")]
        RAM -->|Chunk 3: 00:10 - 00:15| H5_3[("HDF5 Block 3 (Committed)")]
        RAM -->|Active Chunk| H5_4[("Active In-Flight Slice")]
    end

    subgraph Hazard ["Accidental Power Failure @ 00:17"]
        Crash["💥 Sudden Power Cut"]
    end

    Crash -.->|Only in-flight slice affected| H5_4
    H5_1 & H5_2 & H5_3 ==> Protected[("✅ 00:00 - 00:15 Fully Safe on Disk")]
```

### 1. Bounded Data Loss Guarantee
Because HERMES flushes data to disk in periodic, self-contained increments (defined by `flush_period_s` in your YAML configuration, typically 2.0 to 5.0 seconds), **data loss in any catastrophic failure is strictly bounded**:

* If a computer abruptly loses power 45 minutes into an experiment, **44 minutes and 57 seconds of data are already safely committed to disk**.
* Only the unwritten samples currently sitting in RAM during that final 3-second flush interval can be lost.

### 2. Network Link Auto-Healing
If a wearable host moves out of Wi-Fi range or experiences RF packet loss, the Master and Slave brokers do not crash the experiment.

* The local wearable host continues recording and flushing its own data to its local SSD.
* The ZeroMQ network layer enters an automatic retry loop, re-establishing telemetry exchange as soon as the patient returns within range without requiring a restart.

---

## Post-Hoc Data Recovery CLI Tools

If an experiment terminates abnormally before file headers are written (for example, if the terminal was closed forcibly or the computer froze), video and HDF5 containers may be marked as "unfinalized."

HERMES provides built-in recovery commands to salvage and repair these files:

### 1. Repairing HDF5 Sensor Files
When an HDF5 file is not closed cleanly, its object tree index may not be flushed to the file trailer. Run:

```bash
hermes-cli recover-h5 ./data/corrupted_session/sensor_data.h5
```

The recovery utility:

1. Scans raw dataset byte offsets directly from the binary file.
2. Reconstructs missing chunk indices and temporal metadata.
3. Rewrites the HDF5 superblock, producing a clean, standard `.h5` file fully readable by Python (`h5py`), MATLAB, or PysioViz.

### 2. Salvaging Unfinalized MKV / MP4 Video Streams
When MP4 video files are interrupted before completion, the `moov` atom (which contains frame timing indices) is absent, rendering the video unplayable in standard media players.

To reconstruct unfinalized video containers:

```bash
hermes-cli recover-video ./data/corrupted_session/camera_front.mp4
```

HERMES leverages its bundled FFmpeg engine to parse raw H.264/MJPEG bitstream NAL units, reconstruct the timing index using the sensor `toa_s` capture stamps, and wrap the stream in a fully valid, playable container without any video quality loss.

---

## Clinical Protocol Recommendation

!!! tip "Recommended Storage Configuration for Patient Trials"
    Set `flush_period_s: 2.0` in your experiment configuration. A 2-second flush period provides the optimal balance between high disk write efficiency and minimal failure exposure ($\le 2$ seconds of worst-case data loss).
