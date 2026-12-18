---
hide:
  - tags
tags:
  - engineering
---

# Realtime Latency & Benchmark Analysis

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

<h2>The Closed-Loop Benchmarks</h2>

In wearable robotics and neuromotor assistance, **latency determines whether an intervention helps or harms**.

* In **powered lower-limb exoskeletons** (e.g., [RevalExo](../case_studies/revalexo.md)), locomotion activity transitions and assistive torque adaptation must trigger within tight gait events; late actuation disrupts human biomechanics, risks tripping and lack of confidence in the device.
* In **Parkinson's Freezing of Gait (FOG)** cueing (e.g., [AID-FOG](../case_studies/aidfog.md)), cue delivery must arrive during the pre-freeze motor hesitation phase to restore normal locomotion rhythm.

---

## Empirical Benchmark Findings

Closed-loop HERMES latency was rigorously benchmarked across representative synthetic **intra-host** (processes on the same computer) and **inter-host** (distributed processes over Wi-Fi and Gigabit Ethernet) configurations; the suitability for real-world applications is further [demonstrated](../case_studies/index.md). The full benchmarking suite is open-sourced in [`hermes-benchmark`](https://github.com/maximyudayev/hermes-benchmark).

!!! note
    More breakdown soon!

---

### Intra-Host Latency

On a single host (e.g., streaming from a local sensor interfacing process to a closed-loop PyTorch AI process):

<div class="hermes-grid">
  <div>
    <img src="../../assets/images/latency_intra_freq.png" alt="Intra-host Latency vs Frequency" width="100%" />
    <div class="figure-caption">Figure 1: Intra-host latency of 1 kB payload across sampling frequencies (1 Hz to 2 kHz).</div>
  </div>
  <div>
    <img src="../../assets/images/latency_intra_msgsize.png" alt="Intra-host Latency vs Message Size" width="100%" />
    <div class="figure-caption">Figure 2: Intra-host latency at 100 Hz across payload sizes (1 B to 100 KB).</div>
  </div>
</div>

#### Key Takeaways
* **Sub-Microsecond Dispatch**: Volume of samples has negligible effect on latency of representative telemetry.
* **Payload Invariance**: Transfer latency is virtually flat at target wireless transfer rates ($\sim100$ Hz) for payloads $\le 100,000$ kB.

---

### Inter-Host Latency

Across separate physical computers connected over a local Gigabit Ethernet and Wi-Fi network:

<div class="hermes-grid">
  <div>
    <img src="../../assets/images/latency_inter_freq.png" alt="Inter-host Latency vs Frequency" width="100%" />
    <div class="figure-caption">Figure 3: Inter-host latency of 1 kB payload across sampling frequencies (1 Hz to 2 kHz)</div>
  </div>
  <div>
    <img src="../../assets/images/latency_inter_msgsize.png" alt="Inter-host Latency vs Message Size" width="100%" />
    <div class="figure-caption">Figure 4: Inter-host latency at 100 Hz across payload sizes (1 B to 100 KB).</div>
  </div>
</div>

#### Key Takeaways
* **End-to-End Latency**: Primarily lifted by the local network transmission latency; remains predictable and consistent with intra-host figures ($\le 10\,\text{ms}$).

---

### Distributed Time Synchronization

!!! note
    BLE and NTP synchronization directly on sensors coming soon!

Automated local NTP configuration of HERMES establishes continuous sub-millisecond synchronization on the heterogeneous devices network:

<div align="center">
  <img src="../../assets/images/sync_ntp.png" alt="NTP Synchronization Stability" width="75%" />
</div>
<div class="figure-caption">Figure 5: Time offset distribution between Master and Slave hosts running local NTP barrier synchronization.</div>

