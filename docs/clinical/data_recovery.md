---
hide:
  - tags
tags:
  - clinical
---

# Data Recovery & Fail-Safety

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-deployments">Tooling</span>
</div>

!!! note
    Details coming soon!

<h2>Protecting Clinical Data from Real-World Hazards</h2>

In laboratory and hospital environments, unforeseen incidents happen:

- A patient steps on a power strip or kicks a power supply.
- A wireless companion computer runs out of battery mid-trial.
- A Wi-Fi router experiences temporary interference.
- A researcher's computer crashes.
- A sensor wire gets loose.

Traditional data collection tools often corrupt files and lose data if the software does not exit cleanly. **HERMES was explicitly engineered as a robust fail-safe architecture to ensure that no trial session is wasted.**

---

## The HERMES Data Integrity Architecture

```mermaid
flowchart TD
    subgraph Ingestion ["Continuous Ingestion"]
        S["Sensors & Cameras"] -->|Zero-Copy Ring Buffers| RAM["Shared Memory"]
    end

    subgraph PeriodicFlush ["Periodic Disk Commits (e.g. Every 5 Seconds)"]
        RAM -->|Chunk 3: 00:10 - 00:15| H5_3[("HDF5 Block 3 (Committed)")]
        RAM -->|Chunk 2: 00:05 - 00:10| H5_2[("HDF5 Block 2 (Committed)")]
        RAM -->|Chunk 1: 00:00 - 00:05| H5_1[("HDF5 Block 1 (Committed)")]
        RAM -->|Current Chunk| H5_4[("Active In-Flight Slice")]
    end

    subgraph Hazard ["Accidental Power Failure @ 00:17"]
        Crash["💥 Sudden Power Cut"]
    end

    Crash -.->|Only in-flight slice affected| H5_4
    H5_1 & H5_2 & H5_3 ==> Protected[("✅ 00:00 - 00:15 Fully Safe on Disk")]
```

### Bounded Data Loss Guarantee
Because HERMES flushes data to disk in periodic, self-contained increments (defined by `stream_period_s` in your YAML configuration, typically *L*=1-30 seconds), **data loss in any catastrophic failure is strictly bounded**:

* If a computer abruptly loses power 45 minutes into an experiment, **44 minutes and 57 seconds of data are already safely committed to disk**.
* Only the unwritten samples currently sitting in RAM during that final *L*-second flush interval can be lost.

### Network Link Auto-Healing
If a wearable host moves out of Wi-Fi range or experiences RF packet loss, the Master and Slave brokers do not crash the experiment.

* The local wearable host continues recording and flushing its own data to its local SSD.
* The ZeroMQ network layer enters an automatic retry loop, re-establishing telemetry exchange as soon as the patient returns within range without requiring a restart.

---

## (`alpha`): Post-Hoc Data Recovery CLI Tools

If an experiment terminates abnormally before file headers are written (for example, if the terminal was closed forcibly or the computer froze), video and HDF5 containers may be marked as "unfinalized."

HERMES provides built-in recovery commands to salvage and repair these files:

### Repairing HDF5 Sensor Files
When an HDF5 file is not closed cleanly, its object tree index may not be flushed to the file trailer. Run:

```bash
hermes-cli recover-hdf5 ./data/corrupted_session/sensor_data.hdf5
```

The recovery utility:

1. Scans raw dataset byte offsets directly from the binary file.
2. Reconstructs missing chunk indices and temporal metadata.
3. Rewrites the HDF5 superblock, producing a clean, standard `.hdf5` file fully readable by Python (`h5py`), MATLAB, or PysioViz.

### Salvaging Unfinalized MKV / MP4 Video Streams
When MP4/MKV video files are interrupted before completion, the `moov` atom (which contains frame timing indices) is absent, rendering the video unplayable in standard media players.

To reconstruct unfinalized video containers:

```bash
hermes-cli recover-video ./data/corrupted_session/camera_front.mkv
```

HERMES leverages separately installed FFmpeg engine to parse raw H.264/MJPEG bitstream NAL units, reconstruct the timing index using the sensor `toa_s` capture stamps, and wrap the stream in a fully valid, playable container without any video quality loss.

---

## Clinical Protocol Recommendation

!!! tip "Recommended Storage Configuration for Patient Trials"
    Set `stream_period_s: 10.0` in your experiment configuration. A 10-second flush period provides the optimal balance between high disk write efficiency and minimal failure exposure (< 10 seconds of worst-case data loss).
