---
hide:
  - tags
tags:
  - clinical
---

# Clinical & Trial Lead Guide

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
</div>

!!! note
    Details coming soon!

<h2>Reliable Multimodal Sensing for Clinical Trials</h2>

In clinical research—whether assessing neurological motor impairment, recording continuous physiological signals, or testing wearable intervention devices - **data loss and trial aborts are unacceptable**. Patient fatigue, strict clinical protocols, and limited trial windows mean that every recording session must count.

Traditional research setups often rely on separate, uncoordinated software for each piece of equipment (e.g., one proprietary software for sEMG, another for optical motion capture, and a third for video). This fragmentation introduces:

1. **Clock Drift & Desynchronization**: Unsynchronized timestamps across recording laptops.
2. **Fragile Workflow**: If one system crashes, the entire trial is desynchronized or ruined.
3. **Complex Manual Overhead**: Trial leads must manually press "record" across multiple computers.

**HERMES eliminates this friction** by unifying all sensing hardware into a coordinated, synchronized distributed network operated from a single console or visual interface.

<!-- ---

## The Four Clinical Guarantees

``` mermaid
flowchart LR
    G1["1. Sub-Millisecond Time Sync\nDistributed NTP & Barrier Locks ensure all sensors share an identical time base"]
    G2["2. Bounded Failure Impact\nPeriodic disk flushes isolate data: a failure never corrupts previously recorded blocks"]
    G3["3. Post-Hoc Data Recovery\nAutomated CLI repair tools resurrect unclosed HDF5 & video files after sudden power loss"]
    G4["4. Instant Emergency Abort\nImmediate clinician safety cutoff via single-key CLI or GUI trigger for wearable robotics"]

    G1 --- G2 --- G3 --- G4
```

### 1. Unified Time Base Across All Devices

Every sample recorded in HERMES—whether from a wireless foot insole, an onboard exoskeleton sensor, or an external 120 FPS camera—is stamped with a high-precision capture timestamp (`toa_s`, Unix epoch seconds). Distributed network clocks are continuously aligned via local Network Time Protocol (NTP) barriers, guaranteeing sub-millisecond temporal correlation across all study devices.

### 2. Zero Unrecoverable Data Loss

HERMES does not wait until the end of a 60-minute trial to save your data to disk. The system continuously writes data to disk in periodic flushes (typically every 2 to 5 seconds). If a sensor runs out of battery, a cable is bumped, or a patient steps out of range:

- **The experiment continues running** and automatically re-establishes the link when the device reconnects.
- **Prior data is already securely flushed to disk**.
- In the worst-case scenario of a sudden power outage, at most **one flush period** of data is affected.

### 3. Automated File Repair Tools

If an experiment is forcibly interrupted (e.g., wall power unplugged before pressing Stop), traditional HDF5 and MP4 containers can become corrupt due to unwritten file headers. HERMES includes dedicated command-line repair utilities that reconstruct unfinalized index tables, salvaging the entire recording session without manual hexadecimal editing.

### 4. Clinician Safety & Emergency Stop

When operating closed-loop robotics (such as powered exoskeletons or active prostheses), patient safety is the highest priority. HERMES provides built-in emergency stop triggers that can be mapped to dedicated keyboard commands or UI buttons. Pressing the emergency trigger instantly disarms all closed-loop pipelines while keeping sensor recording active to capture the aftermath safely.

---

## How Clinicians Interact with HERMES

While engineers configure the low-level communication parameters, clinicians interact with HERMES through clean, human-centered interfaces:

```
[ Visual Node Diagramming Tool ]
             │
             ▼ (Automatic Generation)
   [ experiment.yml ]
             │
             ▼
[ Single-Command Trial Launch ]
             │
             ▼
[ PysioViz Live Visualization & Post-Hoc Annotation ]
```

1. **Visual Experiment Designer**: Build your study setup by dragging and dropping sensor blocks and configuring trial names—no programming or manual YAML editing required.
2. **One-Touch Launch**: Run the entire multi-computer lab setup with a single launch command (`hermes-cli run study.yml`). Master and slave computers connect and synchronize automatically over the local network.
3. **PysioViz Post-Hoc Annotation**: Load the recorded HDF5 and video files into [PysioViz](https://github.com/maximyudayev/pysioviz) for synchronized timeline visualization, gait event labeling, and AI dataset generation.

---

## Explore the Clinical Track

- **[Pre-Flight Checklist & Study Setup](study_setup.md)**: Recommended protocol preparation, room setup, and network validation.
- **[Visual Node Designer](visual_designer.md)**: Creating and modifying experiment configurations visually.
- **[Session Management & Emergency Safety](session_management.md)**: Starting, monitoring, and safely aborting trial sessions.
- **[Data Recovery & File Repair](data_recovery.md)**: Rescuing data after sudden computer crashes or power outages. -->
