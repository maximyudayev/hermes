---
hide:
  - tags
tags:
  - engineering
---

# Distributed Broker & Barrier Synchronization

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

<h2>Multi-Host Coordination Without Manual Chaos</h2>

In complex biomechatronic setups, hardware is inherently distributed across multiple connected computing devices:

 - A **Master Workstation** managing experiment logging and operator UI.
 - A **Wearable Companion** (e.g., NVIDIA Jetson or LattePanda 3 Delta) worn on the body.
 - An **Embedded Robot Controller** (e.g., Raspberry Pi, FPGA, or an SBC) driving the wearable robot.
 - A **Motion Capture Laptop** interfacing Vicon, inertial MoCap or optical high-speed cameras.

Manually starting terminals across four computers, synchronizing system clocks, and coordinating start triggers within milliseconds is error-prone. **HERMES orchestrates the entire distributed lifecycle.**

---

## Detailed FSM State Transitions

The core of each Broker is governed by a deterministic state machine:

```mermaid
stateDiagram-v2
    [*] --> InitState
    [*] --> KillState
    InitState --> SyncNodeBarrierState
    InitState --> KillState
    SyncNodeBarrierState --> SyncBrokerBarrierState
    SyncNodeBarrierState --> KillState
    SyncBrokerBarrierState --> SubscribeState
    SyncBrokerBarrierState --> KillState
    SubscribeState --> StartState
    SubscribeState --> KillState
    StartState --> RunningState
    StartState --> KillState
    RunningState --> KillState
    KillState --> JoinNodeState
    JoinNodeState --> JoinBrokerState
    JoinBrokerState --> [*]
```

1. **`InitState`**: The Broker binds the 4 standard ZeroMQ coordination ports:
    * `PORT_FRONTEND` (`42070`): Ingestion for local node publishers.
    * `PORT_BACKEND` (`42069`): Outgoing broadcast for local node subscribers.
    * `PORT_SYNC_HOST` (`42071`): In-host handshake and setup barrier.
    * `PORT_SYNC_REMOTE` (`42072`): Cross-broker handshake and clock agreement barrier.
    * `PORT_KILL` (`42066`): Out-of-band high-priority termination and emergency stop signal.
2. **`SyncNodeBarrierState`**: The broker blocks until all local processes declared in the YAML configuration check in via `CMD_HELLO`.
3. **`SyncBrokerBarrierState`**: Once local nodes are verified, Slave Brokers check in with the Master Broker over TCP. If a slave drops or times out, the master displays the exact unreachable IP.
4. **`SubscribeState`**: Global topic mappings are resolved. Sockets configure subscription filters (`zmq.SUBSCRIBE`) so that high-bandwidth streams are routed only to the hosts that explicitly require them.
5. **`StartState`**: To eliminate millisecond launch offsets caused by thread scheduling, the Master Broker sets an absolute target execution timestamp (\(T_{\text{start}} = \text{now} + 5.0\,\text{s}\)). All hosts enter a precision spin-wait loop until NTP clock reaches \(T_{\text{start}}\), firing their capture loops at the identical microsecond.
6. **`RunningState`**: Real-time steady state. Periodic heartbeats ensure node health.
7. **`KillState`**: Upon receiving a **Shift+Q** abort signal, the broker sends federated `CMD_KILL` to every node in the setup.


8. **`JoinNodeState`**: Releases shared memory locks, waits for the background `Storage` processes to finalize HDF5 trailers, and terminates remote SSH sessions cleanly.
9. **`JoinBrokerState`**: Releases shared memory locks, waits for the background `Storage` processes to finalize HDF5 trailers, and terminates remote SSH sessions cleanly.
