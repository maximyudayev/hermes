---
hide:
  - tags
tags:
  - deployments
---

# AidWear: Daily Ambulation Active Leg Prosthesis

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-deployments">Deployments</span>
</div>

<div align="center">
  <img src="../assets/images/aidwear.jpg" alt="Powered adaptive prosthesis supporting in-the-wild activities of transfemoral and transtibial amputees" />
</div>

<div class="figure-caption">A transfemoral prosthesis wearer going about their day on an intelligent active knee-ankle device.</div>

## Clinical Challenge: Naturalistic Amputated Ambulation

People who lost a leg rely on prostheses to restore agency. Passive devices are robust, but have limited assistance for propelling or lowering movements and cause gait assymetry that causes downstream anatomical complications. Active prostheses aim to mimic natural function of the lost limb. However, proprioception, real-time wearer state understanding and intervention remain a challenging bottleneck for ecological assited movement:

* **Large Heterogeneous Data**: Real-time acquisition and processing of physiological, contextual and behavioral data from diverse on-body sensors, cameras and actuators impose a high toll on a system that must work reliably and predictably thorughout the day.
* **Human in the Loop Personalization**: A person is dynamic - fatigue and stump soreness change movement patterns and produce compensatory motions.
* **Real-world is not Predefined**: Real-world activities are not limited to level-ground walking - moving around the house requires complex chains of high-fidelity motions adjusted by the wearer in response to the interaction with the environment.

---

## The HERMES AidWear Solution

The **AidWear** project used HERMES to rapidly develop a highly-integrated transfemoral and transtibial prostheses for intent-based AI-driven restorative gait control in challenges activities of daily living defined by the [CYBATHLON challenge](https://cybathlon.com/):

!!! note
    Update coming soon!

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

!!! note
    Details coming soon!

---

## Clinical Impact

!!! note
    Details coming soon!
