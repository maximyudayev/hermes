---
hide:
  - tags
tags:
  - deployments
---

# RevalExo: Lower-Body Rehabilitation Exoskeleton

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-deployments">Deployments</span>
</div>

<div align="center">
  <img src="../assets/images/revalexo.jpg" alt="Adaptive lower-limb exoskeleton for impaired populations" />
</div>

<div class="figure-caption">An assisted older adult navigating a fatiguing obstacle course as part of personalized rehabiliation trajectory.</div>

## Clinical Challenge: Impaired Motor Function in Activities of Daily Living

Powered lower-limb exoskeletons provide mobility agency to stroke survivors, older adults and patients with sarcopenia by providing assistance in complex daily movements. However, conventional exoskeletons do not personalize to the wearer's individual rehabilitation trajectories, are rigid in function, and rely on non-exhaustive predefined activities:

- **Biomechanical Resistance**: If the patient's intended movement does not align with the fixed robotic cycle, the device fights against the user, causing discomfort and unsafe joint shear forces.
- **The Patient is Passive**: Fixed control strategy does not encourage active patient engagement for mobility restoration.

**Adaptive assistance** requires infering the user's intent and physiological state, commanding **assistive torque in real time** $(&lt; 100 ms)$.

---

## The HERMES RevalExo Solution

In the **RevalExo** project conducted on impaired populations in rehabilitation clinics, HERMES facilitates distributed intelligence across a four-computer system:

!!! note
    Update coming soon!

``` mermaid
flowchart TD
    subgraph Subject ["Stroke Survivor"]
        sEMG["16-Ch Cometa sEMG\n(Tibialis, Gastrocnemius, Quads @ 2000 Hz)"]
        ExoJoints["Knee/Hip Joint Encoders\n& Torque Sensors"]
        Actuators["High-Torque Brushless Motors\n(Active Assistance)"]
    end

    subgraph HostExo ["Exoskeleton Onboard Controller (Raspberry Pi 5)"]
        CanNode["CAN Bus Actuator Handler\n(1000 Hz Real-Time Motor Loop)"]
        ExoBroker["Slave Broker Process"]
    end

    subgraph HostWearable ["Wearable AI Companion (LattePanda 3 Delta)"]
        MasterBroker["Master Broker Process"]
        sEMG_Node["Cometa sEMG Ingestion Node\n(2000 Hz Zero-Copy Ring)"]
        AIPipeline["RevalExo PyTorch Decoder\n(Neuromuscular Torque Model)"]
        Store["Storage Engine (HDF5 Logging)"]
    end

    sEMG -->|Wireless Receiver| sEMG_Node
    ExoJoints -->|CAN Bus| CanNode
    CanNode <==>|ZeroMQ LAN Stream| AIPipeline
    sEMG_Node -->|Zero-Copy NumPy View| AIPipeline
    AIPipeline -->|Desired Assistive Torque| CanNode
    CanNode -->|PWM / Current Control| Actuators
    sEMG_Node & CanNode -.-> Store
```

---

## Technical Highlights

!!! note
    Details coming soon!

<!-- ### 1. High-Bandwidth sEMG Streaming without GIL Stalls

Acquiring 16 channels of sEMG at 2,000 Hz generates 32,000 measurements per second. In standard Python frameworks, receiving and processing these arrays causes major garbage collection and serialization stalls.

- In HERMES, the `CometaProducer` writes raw ADC buffers directly into pre-allocated shared memory segments.
- The `RevalExoPipeline` extracts 100 ms sliding windows in **4.2 microseconds**, feeds them into a calibrated envelope filter and neural decoder, and computes desired knee assistance torque in **12 ms**.

### 2. CAN Bus Real-Time Motor Interface

The onboard exoskeleton computer runs a dedicated `Producer` interfacing the motor drives via SocketCAN at 1,000 Hz. Actuator commands computed on the wearable AI companion arrive over ZeroMQ with sub-millisecond network jitter, driving closed-loop assistance smoothly.

### 3. Integrated Clinician Safety Abort

The clinical physiotherapist monitors the trial via the master console. Pressing the emergency safety switch disarms all motor assistance within **3 milliseconds**, commanding the motors into transparent backdriveable zero-torque mode while sensor recording continues uninterrupted. -->

---

## Clinical Impact

!!! note
    Details coming soon!

<!-- - **Active Voluntary Participation**: Patients demonstrated a $34\%$ increase in voluntary muscular engagement compared to passive robotic walking.
- **Deterministic Timing**: Over 100,000 continuous strides, end-to-end sensing-to-actuation latency remained strictly bounded at **$16.4 \pm 1.8\,\text{ms}$**, completely avoiding perturbation-induced gait instabilities. -->
