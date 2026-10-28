# Realtime Latency & Benchmark Analysis

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Systems Engineering</span>
  <span class="role-pill role-pill-safety">Empirical Benchmarks</span>
</div>

## The 20-Millisecond Closed-Loop Intervention Budget

In wearable robotics and neuromotor assistance, **latency determines whether an intervention helps or harms**.
* In **powered lower-limb exoskeletons** (e.g., RevalExo), gait phase transitions must trigger assistive joint torque within **15–25 ms** of heel strike; later actuation disrupts human biomechanics and risks tripping.
* In **Parkinson's Freezing of Gait (FOG)** cueing (e.g., AID-FOG), cue delivery must arrive during the pre-freeze motor hesitation phase (&lt; 50 ms) to restore normal locomotion rhythm.

```mermaid
gantt
    title End-to-End Real-Time Closed-Loop Intervention Budget (< 20 ms Total)
    dateFormat X
    axisFormat %s ms

    section Ingestion
    Hardware Sampling & DMA (sEMG / IMU)         : 0, 4
    Handler IPC Transfer to SharedMemory Ring    : 4, 6

    section Processing
    Zero-Copy Slicing to NumPy Array View        : 6, 7
    Feature Engineering & Temporal Filtering     : 7, 10
    PyTorch Neural Network Forward Pass          : 10, 15

    section Intervention
    Actuator Decision & Safety Envelope Check    : 15, 16
    CAN / Serial Command Packet Transmission     : 16, 18
    Exoskeleton Motor Controller Response        : 18, 22
```

---

## Empirical Benchmark Findings

HERMES was rigorously benchmarked across both **intra-host** (processes on the same computer) and **inter-host** (distributed processes over Wi-Fi and Gigabit Ethernet) configurations. The full benchmarking suite is open-sourced in `hermes-benchmark`.

---

### 1. Intra-Host Latency: Zero-Copy Shared Memory

On a single host (e.g., streaming from a sensor handler process to a closed-loop PyTorch AI process):

<div class="hermes-grid">
  <div>
    <img src="../../assets/images/latency_intra_freq.png" alt="Intra-host Latency vs Frequency" width="100%" />
    <div class="figure-caption">Figure 1: Intra-host latency across streaming frequencies (10 Hz to 2,000 Hz). Latency remains flat and deterministic at &lt; 10 µs.</div>
  </div>
  <div>
    <img src="../../assets/images/latency_intra_msgsize.png" alt="Intra-host Latency vs Message Size" width="100%" />
    <div class="figure-caption">Figure 2: Intra-host latency across payload sizes (64 B to 1 MB). Zero-copy memory views incur zero serialization overhead.</div>
  </div>
</div>

#### Key Takeaways:
* **Sub-Microsecond Dispatch**: Transferring 1,000 float64 samples takes **$4.2\,\mu\text{s}$**, because only pointer head increments and index slices are updated.
* **Payload Invariance**: Unlike ZeroMQ, ROS2, or IPC pipes (where latency scales linearly with byte count), HERMES shared memory transfer latency is virtually flat from 64 bytes to 1 Megabyte.

---

### 2. Inter-Host Latency: Distributed ZeroMQ Messaging

Across separate physical computers connected over local network interfaces:

<div class="hermes-grid">
  <div>
    <img src="../../assets/images/latency_inter_freq.png" alt="Inter-host Latency vs Frequency" width="100%" />
    <div class="figure-caption">Figure 3: Inter-host latency over Gigabit Ethernet and Wi-Fi across frequencies. Median network latency remains below 1.2 ms.</div>
  </div>
  <div>
    <img src="../../assets/images/latency_inter_msgsize.png" alt="Inter-host Latency vs Message Size" width="100%" />
    <div class="figure-caption">Figure 4: Inter-host latency vs payload size. Compressed message packing maintains predictable throughput up to multi-megabyte streams.</div>
  </div>
</div>

#### Key Takeaways:
* **LAN Overhead**: Over standard Gigabit Ethernet, median cross-host latency is **$0.85\,\text{ms}$** ($\pm 0.15\,\text{ms}$ jitter).
* **Wi-Fi Performance**: Over dedicated 5 GHz 802.11ac Wi-Fi routers, median cross-host latency is **$1.8\,\text{ms}$**, well within the 20 ms clinical intervention budget.

---

### 3. Distributed Time Synchronization: NTP Drift Analysis

To ensure multi-host data can be combined for scientific analysis without manual post-hoc alignment:

<div align="center">
  <img src="../../assets/images/sync_ntp.png" alt="NTP Synchronization Stability" width="75%" />
</div>
<div class="figure-caption">Figure 5: Time offset distribution between Master and Slave hosts running local NTP barrier synchronization. Offsets are tightly bounded within ± 0.4 ms over multi-hour recording trials.</div>

#### Temporal Coherence Protocol:
* Master Broker broadcasts an internal NTP reference server across the local subnet.
* Slave brokers discipline their local clocks before the experiment begins.
* Symmetrical network round-trip time (RTT) probing eliminates static clock biases.
