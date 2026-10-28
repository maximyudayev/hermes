# Distributed Broker & Barrier Synchronization

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Systems Engineering</span>
  <span class="role-pill role-pill-safety">Distributed Topology</span>
</div>

## Multi-Host Coordination Without Manual Chaos

In complex biomechatronic setups, hardware is inherently distributed across multiple computing platforms:
* A **Master Workstation** managing experiment logging and operator UI.
* A **Wearable Companion PC** (e.g., LattePanda 3 Delta or Jetson Orin Nano) worn in a backpack.
* An **Embedded Robot Controller** (e.g., Raspberry Pi 5 or STM32/Linux SBC) driving exoskeleton actuators.
* A **Motion Capture Laptop** interfacing Vicon or optical high-speed cameras.

Manually starting terminals across four computers, synchronizing system clocks, and coordinating start triggers within milliseconds is error-prone. **HERMES automates the entire distributed lifecycle via an integrated Master-Slave Broker Finite State Machine (FSM).**

---

## Distributed Network Topology

```mermaid
graph TD
    subgraph MasterHost ["Master Workstation (192.168.0.110)"]
        MB["Master Broker Process"]
        MN1["Local Producer Node"]
        MS["Master Storage Flusher"]
    end

    subgraph Slave1 ["Wearable Companion PC (192.168.0.102)"]
        SB1["Slave Broker Daemon"]
        SN1["Movella DOTs Producer"]
        SN2["PyTorch AI Pipeline"]
    end

    subgraph Slave2 ["Exoskeleton Embedded PC (192.168.0.105)"]
        SB2["Slave Broker Daemon"]
        SN3["Actuator Motor CAN Node"]
    end

    MB <==>|SSH Tunnel Auto-Spawn| SB1
    MB <==>|SSH Tunnel Auto-Spawn| SB2

    MB <-->|ZeroMQ TCP :5555-:5558\nXPUB/XSUB Control & Sync| SB1
    MB <-->|ZeroMQ TCP :5555-:5558\nXPUB/XSUB Control & Sync| SB2

    SB1 <-->|Telemetry Stream (ZeroMQ)| SB2
```

---

## Distributed Lifecycle Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as Engineer / Clinician
    participant MB as Master Broker (Host A)
    participant SSH as SSH Subprocess
    participant SB as Slave Broker (Host B)
    participant LN as Local Nodes (Host A)
    participant RN as Remote Nodes (Host B)

    User->>MB: hermes-cli run experiment.yml
    MB->>SSH: Auto-spawn Slave Broker on Host B over SSH
    SSH->>SB: Launch "hermes-cli slave --master 192.168.0.110"
    
    rect rgb(30, 45, 65)
        Note over MB, RN: Phase 1: Local Barrier Synchronization
        LN->>MB: Register (CMD_HELLO)
        MB-->>LN: Ack Registration (CMD_ACK)
        RN->>SB: Register (CMD_HELLO)
        SB-->>RN: Ack Registration (CMD_ACK)
    end

    rect rgb(45, 65, 45)
        Note over MB, SB: Phase 2: Distributed Cross-Host Barrier
        SB->>MB: Connect & Handshake (CMD_HELLO)
        MB-->>SB: Verify Network Latency & Ack (CMD_ACK)
        MB->>RN: Configure Topic Subscriptions (CMD_START)
        MB->>LN: Configure Topic Subscriptions (CMD_START)
    end

    rect rgb(65, 45, 30)
        Note over MB, RN: Phase 3: NTP-Aligned Synchronized Start
        MB->>MB: Compute T_start = UnixEpoch_Now + 3.000s
        MB->>SB: Broadcast Global Start Time T_start (CMD_START_TIME)
        SB-->>MB: Confirm Clock Alignment
        Note over MB, SB: High-Precision Sleep until T_start
        MB->>LN: Release Execution Barrier (CMD_GO)
        SB->>RN: Release Execution Barrier (CMD_GO)
    end

    rect rgb(25, 25, 30)
        Note over LN, RN: Phase 4: Steady-State Streaming & Processing
        LN->>MB: Heartbeat & Health Telemetry
        RN->>SB: Heartbeat & Health Telemetry
    end
```

---

## Detailed FSM State Transitions

The core of each Broker is governed by a deterministic state machine:

```
[InitState] ───────> [SyncNodeBarrierState] ───────> [SyncBrokerBarrierState]
                                                              │
                                                              ▼
[RunningState] <───── [WaitStartState] <─────────── [SubscribeState]
      │
      ▼ (Duration timeout, User 'Q', or Emergency Kill)
[KillState] ────────> [JoinState] ─────────────────> [Exit]
```

1. **`InitState`**: The Broker binds the 4 standard ZeroMQ coordination ports:
   * `PORT_FRONTEND` (`5555`): Ingestion for local node publishers.
   * `PORT_BACKEND` (`5556`): Outgoing broadcast for local node subscribers.
   * `PORT_SYNC_HOST` (`5557`): Cross-broker handshake and clock agreement barrier.
   * `PORT_KILL` (`5558`): Out-of-band high-priority termination and emergency stop signal.
2. **`SyncNodeBarrierState`**: The broker blocks until all local processes declared in the YAML configuration check in via `CMD_HELLO`.
3. **`SyncBrokerBarrierState`**: Once local nodes are verified, Slave Brokers check in with the Master Broker over TCP. If a slave drops or times out, the master displays the exact unreachable IP.
4. **`SubscribeState`**: Global topic mappings are resolved. Sockets configure subscription filters (`zmq.SUBSCRIBE`) so that high-bandwidth streams are routed only to the hosts that explicitly require them.
5. **`WaitStartState`**: To eliminate millisecond launch offsets caused by thread scheduling, the Master Broker sets an absolute target execution timestamp ($T_{\text{start}} = \text{now} + 3.0\,\text{s}$). All hosts enter a precision spin-wait loop until NTP clock reaches $T_{\text{start}}$, firing their capture loops at the identical microsecond.
6. **`RunningState`**: Real-time steady state. Periodic heartbeats ensure node health.
7. **`KillState` / `JoinState`**: Upon receiving an abort signal, the broker sends `CMD_STOP` to every node, releases shared memory locks, waits for the background `Storage` processes to finalize HDF5 trailers, and terminates remote SSH sessions cleanly.
