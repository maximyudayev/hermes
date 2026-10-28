# Development Roadmap

This roadmap outlines planned features, upcoming sensor integrations, and long-term architectural goals for the HERMES framework.

---

## Short-Term Milestones (v1.1 - v1.2)

### 1. Graphical User Interface (`pysio-hermes-gui`)
*   **Objective**: Develop a desktop client to monitor distributed hosts.
*   **Features**:
    *   Real-time plotting of numerical sensor streams.
    *   System health monitor (CPU/RAM metrics per node process).
    *   Remote triggers: START, STOP, and safe shutdown buttons to replace terminal keyboard inputs.

### 2. Audio Capture Node (`pysio-hermes-mic`)
*   **Objective**: Add out-of-the-box support for PC-attached microphones and soundcards.
*   **Features**:
    *   Multi-channel audio capture using `PyAudio`.
    *   Direct streaming into `RawBytesSharedMemoryCircularBuffer` and encoding to MP3/WAV.

---

## Medium-Term Milestones (v1.3 - v1.5)

### 1. Dynamic Network Clock Calibration
*   **Objective**: Compensate for system clock drift dynamically during long experiments.
*   **Features**:
    *   Continuous estimation of clock offsets relative to the master broker.
    *   Post-hoc alignment algorithms to correct HDF5 timestamps dynamically upon collection.

### 2. Expanded Wearable Integrations
*   **Objective**: Add support for additional standard consumer wearables and physiological sensors.
*   **Target Devices**:
    *   Empatica E4 / EmbracePlus (heart rate, EDA, skin temperature).
    *   OpenBCI boards (EEG/EMG streaming).
    *   Polar H10 chest straps (ECG).

---

## Long-Term Vision (v2.0+)

### 1. Dynamic Node Deployment
*   **Objective**: Allow developers to load, start, or stop individual sensor nodes and AI models on a host without restarting the core Broker.
*   **Features**:
    *   Dynamic code injection and socket re-binding.

### 2. Cloud Storage Replication (Auto-Sync)
*   **Objective**: Automated synchronization of data archives to institutional servers (e.g., iRODS, OneDrive, AWS S3).
*   **Features**:
    *   Background uploads triggered immediately after the Broker exits.
    *   Verification of file integrity checks (SHA-256 hashes) before unlinking local copies.
