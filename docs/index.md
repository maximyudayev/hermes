---
hide:
  - navigation
  - toc
  - footer
---

<div align="center">
  <img src="assets/logo_light.png" alt="HERMES Logo" width="420" id="logo-light" />
  <img src="assets/logo_dark.png" alt="HERMES Logo" width="420" id="logo-dark" />
  
  <h3><strong>H</strong>eterogeneous <strong>E</strong>dge <strong>R</strong>ealtime <strong>M</strong>easurement and <strong>E</strong>xecution <strong>S</strong>ystem</h3>
  
  <p><em>The Multimodal Backbone for Your Clinical Data Collection and Closed-Loop AI Healthcare Systems</em></p>

  <p>
    <a href="clinical/"><span class="role-pill role-pill-clinical">🩺 Clinical Track</span></a>
    <a href="architecture/"><span class="role-pill role-pill-engineering">⚙️ Engineering Track</span></a>
    <a href="case_studies/"><span class="role-pill role-pill-safety">🏥 Proven Deployments</span></a>
  </p>
</div>

<!-- ======================================================================= -->
<!-- University & Research Partner Infinite Rotating Carousel                -->
<!-- ======================================================================= -->
<div class="university-carousel-container">
  <div class="university-carousel-heading">Trusted &amp; Validated in Clinical Studies at Leading Research Institutions</div>
  <div class="university-carousel-track">
    <div class="university-carousel-slide">
      <a href="https://www.kuleuven.be" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="KU Leuven">
        <img src="assets/logos/kul.png" alt="KU Leuven" />
      </a>
      <a href="https://www.tudelft.nl" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="TU Delft">
        <img src="assets/logos/tudelft.png" alt="TU Delft" />
      </a>
      <a href="https://www.vub.be" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Vrije Universiteit Brussel">
        <img src="assets/logos/vub.png" alt="Vrije Universiteit Brussel" />
      </a>
      <a href="https://www.uliege.be" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Liege University">
        <img src="assets/logos/uliege.png" alt="Liege University" />
      </a>
      <a href="https://www.tasmc.org.il" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Ichilov Medical Center">
        <img src="assets/logos/ichilov.png" alt="Ichilov Medical Center" />
      </a>
      <a href="https://www.medicalschool-hamburg.de" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Medical School Hamburg">
        <img src="assets/logos/msh.png" alt="Medical School Hamburg" />
      </a>
    </div>
    <div class="university-carousel-slide" aria-hidden="true">
      <a href="https://www.kuleuven.be" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="KU Leuven">
        <img src="assets/logos/kul.png" alt="KU Leuven" />
      </a>
      <a href="https://www.tudelft.nl" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="TU Delft">
        <img src="assets/logos/tudelft.png" alt="TU Delft" />
      </a>
      <a href="https://www.vub.be" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Vrije Universiteit Brussel">
        <img src="assets/logos/vub.png" alt="Vrije Universiteit Brussel" />
      </a>
      <a href="https://www.uliege.be" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Liege University">
        <img src="assets/logos/uliege.png" alt="Liege University" />
      </a>
      <a href="https://www.tasmc.org.il" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Ichilov Medical Center">
        <img src="assets/logos/ichilov.png" alt="Ichilov Medical Center" />
      </a>
      <a href="https://www.medicalschool-hamburg.de" target="_blank" rel="noopener noreferrer" class="university-logo-item" title="Medical School Hamburg">
        <img src="assets/logos/msh.png" alt="Medical School Hamburg" />
      </a>
    </div>
  </div>
</div>

## Designed for Health-Tech & Wearable Robotics

**HERMES** (named after the herald of communication and information) is an integrated ecosystem for **multimodal physiological sensing**, **real-time on-device AI processing**, **human-in-the-loop** and **closed-loop clinical interventions**.
It establishes the foundation for health data pipelines and wearable intelligent systems: your clinical and engineering studies are de-risked with high-quality data and reliable closed-loop interventions.

<div align="center">
  <img src="assets/images/teaser.png" alt="Clinical Experimental Deployments" width="85%" />
</div>
<div class="figure-caption">Overview of translational monitoring-to-intervention clinical pathways enabled with HERMES.</div>

<!--
```mermaid
flowchart LR
    subgraph Sensing ["Multimodal Bio-Sensing"]
        sEMG["Delsys sEMG\n(4000 Hz)"]
        IMU["MVN Analyze / Xsens\n(60 Hz)"]
        CAM["Basler Cameras\n(120 FPS Video)"]
        BIO["TMSi EEG / ECG\n(1000 Hz)"]
    end

    subgraph Core ["HERMES Edge Engine"]
        SHM["Zero-Copy Shared Memory\nLockable Bundled Rings"]
        AI["Edge AI Pipeline\n(PyTorch / Heuristic Control)"]
        HDF5[("Continuous HDF5 & MKV\nPeriodic Aligned Flush")]
    end

    subgraph Actuation ["Realtime Clinical Intervention"]
        EXO["Robotic Exoskeleton\n(Torque Assistance)"]
        FOG["Parkinson's Cueing\n(Acoustic / Somatosensory)"]
        FES["Neurostimulation / FES"]
    end

    Sensing -->|Isolated Handler Process| SHM
    SHM -->|Zero-Copy Views| AI
    SHM -->|Async Offload| HDF5
    AI -->|Sub-20ms Decision| Actuation
```
-->

---

## Tailored For Both Sides of Healthcare Applications

<div class="hermes-grid">
  <div class="hermes-card">
    <h3>🩺 For Clinicians & Trial Leads</h3>
    <p>
      Run complex, multi-device clinical trials with bulletproof data integrity. Even during network disconnects or accidental power outages, experiments auto-recover and data loss is strictly bounded.
    </p>
    <ul>
      <li><strong>Zero Data Loss Guarantee:</strong> Bounded to the local flush period (&lt; 5s).</li>
      <li><strong>Post-Hoc Data Recovery:</strong> CLI repair tools for unfinalized HDF5 & MKV files.</li>
      <li><strong>Visual Node Designer:</strong> Configure trials without touching code or YAML.</li>
      <li><strong>Emergency Stops:</strong> Instant single-keypress clinician safety aborts.</li>
    </ul>
    <div class="hermes-card-footer">
      <a href="clinical/">Explore Clinical Track →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>⚙️ For AI & Robotics Engineers</h3>
    <p>
      Deterministic, multi-process architecture engineered to eliminate GIL contention, achieve microsecond IPC latencies, and orchestrate heterogeneous nodes over local networks.
    </p>
    <ul>
      <li><strong>Zero-Copy Shared Memory:</strong> Lockable bundled rings mapped as NumPy views.</li>
      <li><strong>Distributed Barrier Sync:</strong> Master-Slave FSM over SSH and ZeroMQ.</li>
      <li><strong>PyTorch Edge Wrapper:</strong> Drop-in streaming inference for closed-loop control.</li>
      <li><strong>Out-of-Band Storage:</strong> Concurrent background flushing with zero pipeline stalls.</li>
    </ul>
    <div class="hermes-card-footer">
      <a href="architecture/">Explore Engineering Track →</a>
    </div>
  </div>
</div>

<!-- high-performance Python-native distributed middleware framework designed from first principles.
Unlike traditional robotics frameworks (such as ROS) that struggle with Python's Global Interpreter Lock (GIL) and heavy serialization penalties for high-frequency biomedical streams, HERMES pairs **zero-copy shared memory circular buffers** with **distributed network barrier synchronization**. -->

---

## Proven Observational and Interventional Deployments

HERMES is not a theoretical prototype. It serves as the real-time runtime engine powering major clinical research projects at KU Leuven's e-Media Research Lab:

<div class="hermes-grid">
  <div class="hermes-card">
    <h3>🦾 RevalExo: Rehabilitation Exoskeleton</h3>
    <p>
      Multi-channel sEMG decoding and kinematic stream integration running on an onboard companion computer to command real-time assistive torque on a powered lower-limb rehabilitation exoskeleton.
    </p>
    <div class="hermes-card-footer">
      <a href="case_studies/revalexo/">Read RevalExo Case Study →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🧠 AID-FOG: Longitudinal Monitoring of Parkinson's Gait</h3>
    <p>
      Longitudinal neurological observations in free-living conditions. ulti-sensor data capture across distributed wearable hosts, streaming physiological signals and multi-camera optical validation data continuously to disk with sub-millisecond temporal alignment.
    </p>
    <div class="hermes-card-footer">
      <a href="case_studies/aidfog/">Read AID-FOG Case Study →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>📊 AidWear: Active Leg Prosthesis</h3>
    <p>
      Continuous bilateral shank/foot IMU streaming paired with an edge neural classifier to detect <strong>freezing-of-gait (FOG)</strong> in Parkinson's patients and trigger immediate closed-loop rhythmic sensory cueing.
    </p>
    <div class="hermes-card-footer">
      <a href="case_studies/aidwear/">Read AidWear Case Study →</a>
    </div>
  </div>
</div>

<div class="hermes-placeholder">
  <div class="placeholder-icon">📸</div>
  <div class="placeholder-title">Figure: Clinical Experimental Deployments</div>
  <div class="placeholder-desc">
    Snapshot showing synchronized multimodal data streams (IMU, sEMG, video) captured across 4 distributed hosts during an active exoskeleton gait trial.
  </div>
</div>
<div class="figure-caption">Realtime multimodal data alignment across 4 distributed hosts: LattePanda wearable companion, Raspberry Pi exoskeleton controller, MoCap PC, and multi-camera rig.</div>

---

## Multimodal Sensor & Device Hub

HERMES provides pre-built, production-tested streaming adapters across the gold standards of physiological sensing, biomechanics, and video acquisition:

| Domain | Integrated Subpackages & Hardware |
| :--- | :--- |
| **Biomechanics & MoCap** | `hermes-dots` (Movella DOTs), `hermes-mvn` (Xsens MVN Suit), `hermes-awinda`, `hermes-vicon` (Vicon Nexus) |
| **Physiology & Electrophysiology** | `hermes-cometa` (WavePlus wireless sEMG), `hermes-tmsi` (SAGA EEG/EMG), `hermes-moticon` (OpenGo pressure insoles), `hermes-moxy` (NIRS Muscle O2) |
| **Vision & Eye-Tracking** | `hermes-pupillabs` (Pupil Labs Core eye tracking), `hermes-basler` (Industrial USB3/GigE cameras) |
| **Edge AI & Closed Loop** | `hermes-torch` (PyTorch streaming wrapper), `hermes-gui` (Live telemetry stream dashboard) |
| **Annotation & Post-Processing** | `pysioviz` (PyQt6-based multi-stream visualizer and AI label generator) |

👉 **[Browse the Full Ecosystem & Plugin Hub →](ecosystem/index.md)**

---

## Quick Installation

```bash
# Install HERMES core framework
uv add pysio-hermes

# Add hardware or AI subpackages as needed
uv add pysio-hermes-mvn
uv add pysio-hermes-pupillabs
uv add pysio-hermes-torch
```

---

## Citation & Academic Reference

If you use HERMES in your scientific studies, clinical trials, robotics and AI implementations, please cite and email `maxim [dot] yudayev [at] gmail [dot] com`:

```bibtex
@preprint{yudayev2026hermes,
   title={HERMES: A Unified Open-Source Framework for Realtime Multimodal Physiological Sensing, Edge AI, and Intervention in Closed-Loop Smart Healthcare Applications}, 
   author={Yudayev, Maxim and Carlon, Juha and Lamsal, Diwas and Stefanova, Vayalet and Filtjens, Benjamin},
   year={2026},
   eprint={2601.12610},
   archivePrefix={arXiv},
   primaryClass={eess.SY},
   doi={10.48550/arXiv.2601.12610}, 
}
```
