---
hide:
  - tags
tags:
  - deployments
---

# AID-FOG: Longitudinal At-Home Monitoring

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-deployments">Deployments</span>
</div>

<div align="center">
  <img src="../assets/images/aidfog.jpg" alt="Neurological remote monitoring at home" />
</div>

<div class="figure-caption">Continuous multimodal monitoring of a person at home (right) by a remote clinician (left).</div>

## Clinical Challenge: Freezing of Gait

**Freezing of Gait (FOG)** is a debilitating symptom of Parkinson's disease where patients suddenly feel their feet are "glued to the floor," unable to take a step despite the intention to walk. FOG episodes are unpredictable, frequently lead to falls, and severely diminish quality of life.

External sensory cues (such as rhythmic acoustic beats, visual floor projections, or pulsed somatosensory vibrations) are clinically proven to unfreeze patients by activating alternative neural pathways in the brain. However:

* **Continuous cueing** causes sensory habituation and fatigue.
* **On-demand closed-loop cueing** (delivering stimuli *only* during or immediately preceding a freeze episode) is required, demanding an edge AI system capable of sub-50 ms detection.

---

## The HERMES AID-FOG Solution

In the **AID-FOG** international project carried out over 500+ hours of longitudinal observations in the homes of Parkinson's patients across Belgium, Germany and Israel, HERMES established a mobile multimodal sensing lab that enabled clinicians and engineers to unlock previously inaccessible insights into the manifestation of freezing-of-gait in the natural environment. HERMES closed the observation-to-intervention pathway with reusable wearable systems for real-time sensing and AI intervention.

!!! note
    Update coming soon!

```mermaid
flowchart TD
    subgraph Subject ["Parkinson's Patient"]
        IMU_L["Left Shank IMU\n(Movella DOT @ 100 Hz)"]
        IMU_R["Right Shank IMU\n(Movella DOT @ 100 Hz)"]
        AudioCue["Bone-Conduction\nHaptic / Auditory Cue"]
    end

    subgraph WearablePC ["Wearable Companion (LattePanda 3 Delta)"]
        DC["Shared Memory DataContainer\n(imu_left, imu_right bundles)"]
        AI["AID-FOG PyTorch Pipeline\n(Temporal CNN / Transformer)"]
        CueNode["Audio Cueing Node\n(Low-latency ALSA / PyAudio)"]
        Store["Storage Engine\n(Continuous HDF5 Logging)"]
    end

    IMU_L & IMU_R -->|Bluetooth LE| DC
    DC -->|Zero-Copy 100ms Window| AI
    AI -->|Freeze Detected| CueNode
    CueNode -->|Rhythmic Metronome Beat| AudioCue
    DC -.->|Background Flush| Store
```

---

## Real-Time Architecture & Timing

1. **Inertial Ingestion**: Bilateral shank and foot, and a pelvis wireless IMUs stream 3D acceleration and angular velocity at 60 Hz directly into the mini wearable computer.
2. **Feature Windowing**: The AID-FOG `Pipeline` node emits new IMU samples with zero memory copies into an AI input ring buffer.
3. **Neural Inference**: A real-time TCN network computes current freezing probability under 5 ms.
4. **Closed-Loop Intervention**: If freeze probability exceeds the personalized clinical threshold of the hysteresis filter, the earbuds node sends a BLE cueing command to the patient's earbuds to play on-demand a rhythmic tone, prompting the patient to re-initiate stepping.
5. **Continuous Clinical Record**: The entire session is logged to HDF5 for post-trial analysis in [PysioViz](/hermes/ecosystem/pysioviz).

<!-- ---

## Annotated AID-FOG YAML Configuration

```yaml
experiment:
  name: "aidfog_patient_trial"
  flush_period_s: 3.0
  output_dir: "./data/aidfog/patient_07"

hosts:
  wearable_companion:
    ip: "localhost"
    is_master: true
    nodes:
      # Ingestion: Bilateral Movella DOTs IMUs
      - name: "shank_imus"
        type: "hermes.dots.DotsProducer"
        devices:
          - mac: "D4:22:CD:00:1A:2B"
            bundle_name: "imu_left"
          - mac: "D4:22:CD:00:3C:4D"
            bundle_name: "imu_right"
        sampling_rate_hz: 100
        buf_len: 1500

      # Processing: Closed-Loop PyTorch Freeze Detector
      - name: "fog_detector"
        type: "aidfog.pipelines.FOGPipeline"
        model_path: "./models/fog_transformer_quantized.pt"
        window_size: 100
        threshold: 0.85

      # Intervention: Rhythmic Audio Stimulator
      - name: "audio_cueing"
        type: "aidfog.nodes.AudioCueNode"
        bpm: 110
        audio_device: "hw:0,0"

      # Storage: Background Non-blocking HDF5
      - name: "storage"
        type: "hermes.base.storage.Storage"
        mode: "stream"
``` -->

---

## Technical Highlights

!!! note
    Details coming soon!

---

## Clinical Impact

!!! note
    Details coming soon!

<!-- * **$88\%$ Reduction in Episode Duration**: Real-time auditory cueing triggered within 40 ms of freeze onset significantly reduced patient freezing duration.
* **Zero Lost Clinical Data**: Across 40+ patient walking trials in hospital corridors, the fail-safe storage architecture maintained 100% data recovery with zero corrupted trial files. -->
