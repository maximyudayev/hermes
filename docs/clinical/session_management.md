---
hide:
  - tags
tags:
  - clinical
---

# Session Management & Safety

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
</div>

!!! note
    Details coming soon!

<h2>Operating Clinical Recording Sessions</h2>

Once an experiment is configured, running the trial should be straightforward and safe. HERMES manages distributed processes automatically, allowing the clinical operator to focus entirely on the subject.

---

## Starting a Trial Session

Launch an experiment from the terminal on the Master PC using configuration file exported from [Experiment Builder](visual_designer.md):

```bash
hermes-cli -o data -f experiment.yml -e <sub_folder_1>=<id_1> [<sub_folder_2>=<id_2> ...]
```

When this command executes:

1. The **Master Broker** starts and initializes the local network connections.
2. It automatically logs into all remote hosts (such as a second stationary PC or a wearable AI device) via SSH and starts their respective slave HERMES processes.
3. All devices complete a barrier synchronization handshake.
4. Data streaming and disk recording begin simultaneously across all devices.

```mermaid
sequenceDiagram
    autonumber
    actor Clinician
    participant Master as Master Device
    participant Remote as Slave Devices
    
    Clinician->>Master: Launch "hermes-cli run trial.yml"
    Note over Master, Remote: Automated SSH Handshake & Clock Sync
    Master-->>Clinician: Status: ALL SYSTEMS SYNCHRONIZED
    Master->>Remote: Trigger Synchronized Recording
    loop Until User Stops
        Master-->Remote: Exchange Data
    end
    Clinician->>Master: Press [SHIFT + Q] to Stop The Recording
    Master->>Remote: Trigger Graceful Termination
    Remote-->>Master: Status: SAFELY ENDED AND EXITED 
    Master-->>Clinician: Status: TRIAL COMPLETED
```

---

## Graceful Trial Completion

When the patient finishes their trial protocol:

1. Press `Shift + Q` in the master terminal.
2. The Master Broker broadcasts a synchronized `CMD_STOP` packet to all local and remote nodes.
3. Every node flushes any remaining buffered samples from its shared memory ring buffer to disk.
4. HDF5 datasets and MKV video files, split in chunks of `rotation_period` are properly finalized, closed, and verified.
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
