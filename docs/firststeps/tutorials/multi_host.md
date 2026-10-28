# Distributed Multi-Host Setup

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Distributed Setup</span>
  <span class="role-pill role-pill-safety">Network Orchestration</span>
</div>

## Orchestrating Multi-Computer Experiments Over LAN

In clinical and robotic experiments, hardware is often divided across multiple physical machines:
1. **Master Workstation** (`192.168.0.110`): Optical motion capture, high-res video, centralized logging.
2. **Wearable Companion SBC** (`192.168.0.102`): Backpack-worn LattePanda or Jetson processing body-worn IMUs.
3. **Exoskeleton Robot Controller** (`192.168.0.105`): Raspberry Pi driving CAN motor buses.

HERMES coordinates this distributed cluster automatically over local network interfaces without requiring the user to manually launch terminals on each remote host.

---

## 1. Network & SSH Prerequisites

To allow the Master Broker to auto-spawn remote slave daemons, configure passwordless SSH public key authentication:

### Step 1: Generate SSH Key on Master Host
```bash
ssh-keygen -t ed25519 -C "hermes-master"
```

### Step 2: Copy Public Key to Remote Hosts
```bash
ssh-copy-id user@192.168.0.102
ssh-copy-id user@192.168.0.105
```

Verify that you can log in without typing a password:
```bash
ssh user@192.168.0.102 "echo SSH Connected Successfully"
```

---

## 2. Distributed YAML Topology

In your experiment YAML, declare each remote computer under the `hosts` dictionary:

```yaml
experiment:
  name: "distributed_exoskeleton_trial"
  flush_period_s: 5.0
  output_dir: "./data/trial_01"

hosts:
  # Host 1: Master Station
  master_station:
    ip: "192.168.0.110"
    is_master: true
    nodes:
      - name: "optical_cameras"
        type: "hermes.basler.BaslerProducer"
        frame_rate: 120
      - name: "storage"
        type: "hermes.base.storage.Storage"
        mode: "stream"

  # Host 2: Wearable Companion Computer
  wearable_companion:
    ip: "192.168.0.102"
    user: "pi"
    ssh_port: 22
    is_master: false
    remote_hermes_bin: "/home/pi/.venv/bin/hermes-cli"
    nodes:
      - name: "shank_imus"
        type: "hermes.dots.DotsProducer"
        sampling_rate_hz: 100
      - name: "ai_gait_detector"
        type: "hermes.torch.TorchPipeline"
        model_path: "/home/pi/models/gait_cnn.pt"

  # Host 3: Exoskeleton Embedded Controller
  exoskeleton_controller:
    ip: "192.168.0.105"
    user: "robot"
    is_master: false
    nodes:
      - name: "can_motor_driver"
        type: "exo.nodes.CanMotorNode"
        bus: "can0"
```

---

## 3. What Happens at Execution

When you run `hermes-cli run experiment.yml` on the Master Workstation:

```mermaid
sequenceDiagram
    autonumber
    participant Master as Master Broker (:5555-:5558)
    participant Remote1 as Wearable Companion
    participant Remote2 as Exoskeleton Controller

    Master->>Remote1: SSH: Auto-spawn Slave Broker Daemon
    Master->>Remote2: SSH: Auto-spawn Slave Broker Daemon
    Remote1-->>Master: Check-In & Sync Node Barrier (TCP :5557)
    Remote2-->>Master: Check-In & Sync Node Barrier (TCP :5557)
    Master->>Master: Measure Round-Trip Network Latency
    Master->>Remote1: Align NTP Clocks & Broadcast T_start = now + 3s
    Master->>Remote2: Align NTP Clocks & Broadcast T_start = now + 3s
    Note over Master, Remote2: Synchronous Execution Trigger
```

* **No Manual Coordination**: Remote slave processes are launched in the background via non-blocking SSH tunnels.
* **Auto-Teardown**: When the trial completes or an emergency stop is issued, the master broker automatically issues graceful teardown signals (`CMD_STOP`) across the network and joins all remote processes cleanly.
