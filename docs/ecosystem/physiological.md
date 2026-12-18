---
hide:
  - tags
tags:
  - clinical
  - engineering
---

# Physiology & Behavior

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

!!! note
    Details coming soon!

<h2>Clinical-Grade Physiological and Behavioral Data</h2>

HERMES interfaces medical-grade electrophysiological sensors and systems, streaming heterogeneous high-rate bio-signals directly into a single data collection system.

<!-- ---

## Delsys Trigno Wireless sEMG

Delsys Trigno is a clinical research standard for surface electromyography (sEMG), providing miniature wireless probes with built-in differential amplification.

* **Package**: `pysio-hermes-delsys`
* **Transport**: USB receiver unit (Delsys Trigno Base Station).
* **Sampling Rate**: Up to 4,730 Hz per sEMG channel.
* **Channel Support**: Up to 32 simultaneous wireless electrodes (e.g., Tibialis Anterior, Soleus, Gastrocnemius, Rectus Femoris).
* **Buffer Configuration**: Uses pre-allocated shared memory with symmetric channel grouping, ensuring sample alignment across all muscle channels.

```yaml
# Ingestion block inside experiment.yml
- name: "emg_collector"
  type: "hermes.delsys.DelsysProducer"
  sampling_rate_hz: 4370
  channels: ["TA_L", "SOL_L", "GAS_L", "RF_L", "TA_R", "SOL_R", "GAS_R", "RF_R"]
  buf_len: 40000
```

---

## Cometa WavePlus Wireless sEMG

Cometa WavePlus is a clinical research standard for surface electromyography (sEMG), providing miniature wireless probes with built-in differential amplification.

* **Package**: `pysio-hermes-cometa`
* **Transport**: USB receiver unit (Cometa WavePlus Base Station).
* **Sampling Rate**: Up to 2,000 Hz per sEMG channel (simultaneous 142 Hz 3D IMU auxiliary channels).
* **Channel Support**: Up to 32 simultaneous wireless electrodes (e.g., Tibialis Anterior, Soleus, Gastrocnemius, Rectus Femoris).
* **Buffer Configuration**: Uses pre-allocated shared memory with symmetric channel grouping, ensuring sample alignment across all muscle channels.

```yaml
# Ingestion block inside experiment.yml
- name: "emg_collector"
  type: "hermes.cometa.CometaProducer"
  sampling_rate_hz: 2000
  channels: ["TA_L", "SOL_L", "GAS_L", "RF_L", "TA_R", "SOL_R", "GAS_R", "RF_R"]
  buf_len: 20000
```

---

## TMSi SAGA Physiological System

TMSi SAGA provides ultra-high-impedance, multi-channel electrophysiological data acquisition for High-Density sEMG (HD-sEMG) and EEG.

* **Package**: `pysio-hermes-tmsi`
* **Transport**: Optical fiber interface or USB to Docking Station.
* **Sampling Rate**: Up to 4,000 Hz per channel.
* **Channel Capacity**: 32, 64, or 128 unipolar/bipolar electrophysiological channels.
* **OEM Requirement**: TMSi Python interface or Windows driver DLL.

---

## Moticon OpenGo Wireless Pressure Insoles

Moticon OpenGo insoles measure plantar pressure distribution and temporal gait parameters during unconstrained movement.

* **Package**: `pysio-hermes-moticon`
* **Transport**: Wireless USB ANT+ receiver or Bluetooth LE.
* **Sampling Rate**: Up to 100 Hz.
* **Telemetry Channels**: 16 pressure sensor pads per foot ($N/cm^2$), total Ground Reaction Force ($N$), and 2D Center of Pressure ($COP_x, COP_y$) coordinates.

---

## Pupil Labs Core Eye Tracker

Pupil Labs Core smart glasses record visual gaze behavior, fixations, and pupil dilation in naturalistic tasks.

* **Package**: `pysio-hermes-pupillabs`
* **Transport**: ZeroMQ IPC stream via Pupil Service daemon.
* **Sampling Rate**: Dual 200 Hz eye cameras + 60/120 FPS world-view camera.
* **Telemetry Channels**: 2D normalized gaze coordinates, 3D eye-in-head gaze vectors, and pupil diameter ($mm$).

---

## Moxy Muscle Oxygenation Monitor

Moxy monitors muscle oxygen saturation ($SmO_2$) and total hemoglobin concentration ($tHb$) using near-infrared spectroscopy (NIRS).

* **Package**: `pysio-hermes-moxy`
* **Transport**: ANT+ USB stick or BLE.
* **Sampling Rate**: 0.5 Hz to 2 Hz.
* **Clinical Utility**: Continuous assessment of local muscle fatigue, oxidative metabolism, and hemodynamic recovery in rehabilitation trials. -->
