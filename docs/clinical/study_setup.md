---
hide:
  - tags
tags:
  - clinical
---

# Trial Setup & Pre-Flight Checklist

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
</div>

!!! note
    Details coming soon!

Running a clinical trial with human subjects requires a predictable routine. This guide outlines the recommended protocol for preparing your recording environment, attaching body-worn sensors, and conducting pre-flight verification before bringing a participant into the trial area.

<!-- ---

## Pre-Flight Clinical Checklist

Follow these 5 steps prior to each experimental session:

```mermaid
flowchart LR
    S1["1. Network & NTP\nVerify LAN & Clock Sync"] --> S2["2. Sensor Battery\nCheck & Charge Hardware"]
    S2 --> S3["3. Subject Prep\nSkin Prep & Sensor Mount"]
    S3 --> S4["4. Dry-Run Verification\n5-Second Benchmark Test"]
    S4 --> S5["5. Live Trial\nExecute Protocol"]
```

### Network Infrastructure & Time Synchronization
* Ensure all host computers (e.g., Master Lab PC, Wearable Companion LattePanda, Exoskeleton Controller) are connected to the same dedicated local Wi-Fi router or gigabit switch.
* Verify that the local NTP server is active on the Master PC so that slave clocks synchronize to within $\pm 1\,\text{ms}$.
* Check that SSH access between hosts is active without password prompts (using SSH public key authentication configured by your systems engineer).

### Sensor Placement & Skin Preparation
For electrophysiological sensors (e.g., Cometa WavePlus sEMG or TMSi EEG/EMG):

1. **Skin Cleansing**: Clean the skin over target muscle bellies thoroughly using 70% isopropyl alcohol wipes.
2. **Impedance Check**: Ensure electrode adhesive is firmly in contact with the skin to prevent motion artifacts during dynamic gait.
3. **IMU Alignment**: Secure wireless inertial units (e.g., Movella DOTs) with non-elastic straps over flat bony landmarks (e.g., anterior-medial shank, dorsum of the foot) with the designated reference axis pointing along the segment's anatomical forward direction.

<div class="hermes-placeholder">
  <div class="placeholder-icon">📐</div>
  <div class="placeholder-title">Figure: Sensor Placement Map (AidWear / AID-FOG)</div>
  <div class="placeholder-desc">
    Anatomical diagram indicating recommended sensor attachment locations for bilateral lower-limb IMUs, thigh/calf sEMG electrodes, and wearable companion compute pack.
  </div>
</div>
<div class="figure-caption">Standardized anatomical placement protocol for lower-extremity gait and motor assessment trials.</div>

---

## The 10-Second Dry Run

Before positioning the subject in the gait corridor or exoskeleton, run a brief 10-second test session to verify that all devices check in:

```bash
hermes-cli run test_setup.yml --duration 10
```

### What to check in the terminal output:
1. **All Nodes Checked In**: Look for `[ACK] Registered Node: ...` for each expected sensor.
2. **Zero Storage Drops**: Ensure the storage process displays `Flushing 0 dropped samples`.
3. **Valid Frame Rates**: Verify that camera nodes report their target frame rate (e.g., `120.0 FPS`) and IMUs stream at their rated frequency (e.g., `100 Hz`).

Once the dry run completes, inspect the output directory to confirm that `.h5` files and `.mkv` video streams have been written cleanly.

---

## Subject Ingestion & Calibration Routine

During patient testing, follow a standard initial movement routine:

1. **Neutral Pose (3 seconds)**: Have the subject stand upright and motionless for 3 seconds. This establishes baseline IMU gravity vectors and resting sEMG baselines.
2. **Synchronization Stamp (Optional)**: If using external optical cameras not directly connected to HERMES, have the subject perform a single firm heel strike or foot tap to provide an easily identifiable optical and inertial impulse.
3. **Begin Trial**: Signal the master console operator to initiate recording. -->
