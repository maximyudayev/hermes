# Session Management & Safety

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-safety">Patient Safety</span>
</div>

## Operating Clinical Recording Sessions

Once an experiment is configured, running the trial should be straightforward and safe. HERMES manages distributed processes automatically, allowing the clinical operator to focus entirely on the subject.

---

## 1. Starting a Trial Session

To launch an experiment, open a terminal on the Master PC (or press **Run** in the Visual Designer):

```bash
hermes-cli run experiment.yml
```

When this command executes:

1. The **Master Broker** starts and initializes the local network ports.
2. It automatically logs into all remote hosts (such as an exoskeleton companion computer or wearable backpack) via SSH and starts their respective slave processes.
3. All devices complete a barrier synchronization handshake.
4. Data streaming and disk recording begin simultaneously across all devices.

```mermaid
sequenceDiagram
    autonumber
    actor Clinician
    participant Master as Master Station (hermes-cli)
    participant Remote as Remote Wearables / Exoskeleton
    
    Clinician->>Master: Launch "hermes-cli run trial.yml"
    Note over Master, Remote: Automated SSH Handshake & Clock Sync
    Master-->>Clinician: Status: ALL SYSTEMS SYNCHRONIZED
    Clinician->>Master: Press [SPACE] to Begin Trial Recording
    Master->>Remote: Trigger Synchronized Recording
```

---

## 2. Real-Time Emergency Stop (E-Stop)

When human subjects interact with wearable robots, powered prostheses, or functional electrical stimulation (FES), unexpected patient movements or loss of balance can occur.

HERMES incorporates dedicated **Safety & Emergency Stop Handlers**:

```mermaid
flowchart TD
    EStop["Emergency Stop Triggered\n(Clinician presses ESC or E-Stop Key)"]
    
    subgraph Action ["Immediate Automated Response (< 5 ms)"]
        Disarm["Disarm Actuation Pipelines\nCommand zero torque / disengage motors"]
        SafetyLog["Emit Safety Disarm Event to Storage"]
        KeepRec["Maintain Sensor Recording\nDo NOT shut down cameras/IMUs"]
    end

    EStop --> Disarm
    EStop --> SafetyLog
    EStop --> KeepRec
```

### Safety Features:
* **Immediate Motor Disarm**: Actuator command pipelines are immediately commanded to a passive/safe zero-torque state within milliseconds.
* **Continuous Sensor Logging**: Unlike a hard power cutoff, the HERMES emergency stop **does not abort data collection**. Sensor streams continue recording so that the kinematics and forces leading up to and following the event are completely preserved for post-incident review.
* **Configurable Hotkeys**: Emergency triggers can be mapped to any standard USB button, keyboard hotkey (e.g., `ESC` or `Spacebar`), or wireless handheld clinical clicker.

---

## 3. Graceful Trial Completion

When the patient finishes their trial protocol:

1. Press `Ctrl + C` or enter `q` in the master terminal.
2. The Master Broker broadcasts a synchronized `CMD_STOP` packet to all local and remote nodes.
3. Every node flushes any remaining buffered samples from its shared memory ring buffer to disk.
4. HDF5 datasets and MKV video files are properly finalized, closed, and verified.
5. A summary report is printed indicating total recorded duration, average frame rates, and zero dropped samples.

```
============================================================
              HERMES TRIAL SESSION SUMMARY                  
============================================================
Session Duration:      00:15:32.41
Total Samples (IMU):   93,241 (Rated: 100 Hz | Actual: 99.99 Hz)
Total Frames (Camera): 111,889 (Rated: 120 FPS | Actual: 119.98 FPS)
Buffer Overflows:      0
Unfinalized Files:     0
Status:                SUCCESS (Files cleanly finalized)
Output Location:       ./data/patient_04_session_02/
============================================================
```
