# Clinical Case Studies & Validation

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-engineering">Case Studies</span>
</div>

## Clinically Proven Closed-Loop Implementations

HERMES was developed and validated in real-world human-subject studies at KU Leuven’s e-Media Research Lab. Rather than remaining an abstract framework, it serves as the core real-time infrastructure powering three major clinical research projects:

<div class="hermes-grid">
  <div class="hermes-card">
    <h3>🦾 RevalExo</h3>
    <p>
      <strong>Robotic Rehabilitation Exoskeleton</strong><br>
      Real-time lower-limb kinematics decoding for locomotion intent prediction and assistive torque scaling for adaptive rehabilitation therapy in older adults.
    </p>
    <div class="hermes-card-footer">
      <a href="revalexo/">View RevalExo Deployment →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🧠 AID-FOG</h3>
    <p>
      <strong>Longitudinal Monitoring of Freezing of Gait</strong><br>
      Neurological research in free-living conditions of Parkinson's patient toward real-time detection of freezing episodes and on-demand gait restorative wearable cueing.
    </p>
    <div class="hermes-card-footer">
      <a href="aidfog/">View AID-FOG Deployment →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🦿 AidWear</h3>
    <p>
      <strong>Daily-use Active Leg Prosthesis</strong><br>
      AI and human-in-the-loop enabled powered transfemoral/-tibial prosthesis for use in CYBATHLON activities of daily living.
    </p>
    <div class="hermes-card-footer">
      <a href="aidwear/">View AidWear Deployment →</a>
    </div>
  </div>
</div>

---

## Architectural Comparison Across Deployments

| Project                     | Target Clinical Condition              | Sensing Hardware                                  | Compute Hardware                                 | Real-Time Intervention                                      |
| :-------------------------- | :------------------------------------- | :------------------------------------------------ | :----------------------------------------------- | :---------------------------------------------------------- |
| **[RevalExo](revalexo.md)** | Stroke / Gait Impairment               | 16-channel Cometa sEMG (2000 Hz) + joint encoders | Onboard Exoskeleton PC (Raspberry Pi 5 / Jetson) | Adaptive knee/hip assistive torque commands via CAN bus     |
| **[AID-FOG](aidfog.md)**    | Parkinson's Disease (Freezing of Gait) | Bilateral shank/foot IMUs (100 Hz), smart glasses | Wearable companion computer (LattePanda 3 Delta) | On-body auditory / somatosensory rhythmic cueing            |
| **[AidWear](aidwear.md)**   | Daily Life Ambulatory Monitoring       | IMUs, ECG/PPG, eye tracker, multi-view cameras    | Distributed Master PC + Wearable backpack SBC    | Longitudinal high-fidelity data logging with zero data loss |

---

## The Closed-Loop Intervention Pattern

All three clinical applications utilize the canonical HERMES closed-loop cycle:

``` mermaid
flowchart LR
    subgraph S ["1. Sensing"]
        A["Wearable Sensors\n(IMU, sEMG, Video)"]
    end

    subgraph P ["2. Edge Processing"]
        B["Zero-Copy SharedMemory\nNumPy View Buffer"]
        C["AI Neural Classifier\n(PyTorch Inference)"]
    end

    subgraph I ["3. Realtime Intervention"]
        D["Closed-Loop Actuator\n(Exo Torque / Cueing)"]
    end

    subgraph L ["4. Continuous Persistence"]
        E[("HDF5 & MKV Storage\n(Background Process)")]
    end

    A --> B
    B --> C
    C -->|Sub-20ms Trigger| D
    B -.->|Async Non-Blocking| E
    D -.->|Human Biomechanical Response| A
```

Explore each case study below for detailed hardware architectures, YAML configurations, and clinical outcomes.
