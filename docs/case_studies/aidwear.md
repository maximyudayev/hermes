# AidWear: Daily-use Active Leg Prosthesis

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Case Study</span>
  <!-- <span class="role-pill role-pill-engineering">Distributed Telemetry</span> -->
</div>

## Clinical Challenge: Naturalistic Amputated Ambulation

Clinical assessments conducted solely in sterile hospital gait laboratories often fail to reflect a patient's true mobility and fatigue in daily living. Understanding functional motor capacity requires **longitudinal monitoring in ecological home and community environments**.

However, capturing multi-sensor continuous physiological data in naturalistic settings introduces severe challenges:

* **Heterogeneous Devices**: Synchronizing wireless IMUs, optical eye-tracking smart glasses, external validation video, and cardiovascular telemetry.
* **Network Instability**: Patients move between rooms, through Wi-Fi dead zones, and outdoors.
* **Massive Data Volumes**: Recording multi-camera high-resolution video alongside multi-channel sensor arrays produces hundreds of gigabytes per subject.

---

## The HERMES AidWear Solution

The **AidWear** study at KU Leuven deployed HERMES across a 4-host distributed topology:

```mermaid
graph TD
    subgraph SubjectWearable ["Patient Wearable Rig (Backpack)"]
        W_PC["LattePanda 3 Delta SBC"]
        IMUs["6x Movella DOTs IMUs (100 Hz)"]
        Eye["Pupil Labs Core Eye Tracker (200 Hz)"]
        Cardio["Faros ECG / PPG Sensor"]
    end

    subgraph LabPC ["Gait Lab Master Station"]
        M_PC["Master Workstation"]
        Opto["Xsens MVN MoCap System"]
        Cams["4x Basler 120 FPS Industrial Cameras"]
    end

    IMUs & Eye & Cardio -->|USB / BLE| W_PC
    Opto & Cams -->|Ethernet / USB3| M_PC

    M_PC <==>|Synchronized NTP & ZeroMQ LAN| W_PC
    W_PC -->|Continuous Local SSD Flush| LocalH5[("Wearable HDF5 & MKV")]
    M_PC -->|Continuous Lab SSD Flush| MasterH5[("Lab HDF5 & MKV")]
```

---

## Technical Highlights

### 1. Robust Distributed NTP Barrier Synchronization
Before ambulatory trials begin, the Master PC and Wearable SBC execute the HERMES barrier handshake. Local NTP synchronization disciplines internal oscillator drift, bounding inter-host clock error to **$\pm 0.4\,\text{ms}$** across continuous multi-hour test sessions.

### 2. Zero-Data-Loss Network Resilience
When the patient walked beyond the range of the laboratory Wi-Fi router:

* The wearable companion computer autonomously continued logging IMU, eye-tracking, and ECG data directly to its internal NVMe SSD.
* Upon returning within Wi-Fi coverage, the ZeroMQ connection auto-healed without dropping a single sample.

### 3. Integrated Annotation with PysioViz
Following data capture, the recorded HDF5 files and synchronized MKV video streams were imported directly into [PysioViz](https://github.com/maximyudayev/pysioviz):

* Video playback and multi-channel sensor graphs scroll in lockstep.
* Clinical researchers visually annotated gait events (heel strikes, toe-offs, turns, and freezing episodes) to generate gold-standard ground truth labels for AI training.

<div class="hermes-placeholder">
  <div class="placeholder-icon">🎬</div>
  <div class="placeholder-title">PysioViz Multi-Modal Annotation Interface</div>
  <div class="placeholder-desc">
    Synchronized visualization of multi-angle gait cameras, sEMG signal power envelopes, and 3D IMU angular velocity curves in PysioViz with timeline event annotation markers.
  </div>
</div>
<div class="figure-caption">PysioViz enables seamless multi-modal inspection and ground-truth annotation of raw data captured by HERMES.</div>

---

## Clinical Impact

* **Over 250 Hours of Flawless Recording**: Continuous ambulatory sessions spanning full clinical protocols recorded without a single unrecoverable data corruption incident.
* **Sub-Millisecond Multi-Modal Alignment**: External high-speed video frames matched wearable IMU impact spikes with microsecond precision, eliminating manual synchronization claps or post-hoc cross-correlation shifting.
