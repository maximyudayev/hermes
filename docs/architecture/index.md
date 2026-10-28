# System Architecture

HERMES is designed from the ground up for low-latency, high-throughput, and perfectly synchronized physiological sensing and edge AI processing. Unlike traditional monolithic architectures that suffer from GIL (Global Interpreter Lock) bottlenecks in Python, or message-passing middlewares that introduce massive serialization/deserialization overheads, HERMES combines **multiprocessing zero-copy shared memory** with **distributed network barrier synchronization**.

---

## High-Level Topology

A HERMES experiment is orchestrated across one or more host devices (e.g., a wearable companion, an edge GPU server, a motion capture laptop) on a local network.

```mermaid
graph TD
    subgraph Master Host
        MB[Master Broker]
        MN1[Node 1: Producer]
        MN2[Node 2: Pipeline]
        MS[Storage Process]
    end

    subgraph Slave Host
        SB[Slave Broker]
        SN1[Node 3: Producer]
        SS[Storage Process]
    end

    MN1 <-->|Shared Memory| MB
    MN2 <-->|Shared Memory| MB
    MS <-->|Shared Memory| MN1 & MN2
    
    SN1 <-->|Shared Memory| SB
    SS <-->|Shared Memory| SN1

    MB <==>|ZeroMQ LAN| SB
    MN2 <==>|ZeroMQ LAN| SB
```

*   **Master Broker**: The central orchestrator. It parses the global network config, automatically logs into slave hosts via SSH to spawn their respective brokers, manages network-wide synchronization, and broadcasts global experiment triggers (start/stop).
*   **Slave Broker**: Run on auxiliary hosts. They launch local nodes, synchronize their startup state, and peer with the master broker over the LAN.
*   **ZeroMQ Message Exchange**: Facilitates cross-host communication. Sockets are used exclusively for small control messages, metadata, or network streams. Large local data transfers bypass sockets entirely.

---

## Multiprocessing & Zero-Copy Memory Model

To prevent CPU/GIL contention and ensure real-time performance, every `Node` (sensor producer, AI processor, consumer) and `Storage` writer runs as a **separate OS process**. 

Data is passed locally using **Shared Memory Circular Buffers** mapped directly as `numpy` arrays.

```
+-------------------------------------------------------------+
|                       Shared Memory                         |
|  +-------------------------------------------------------+  |
|  | Circular Buffer (e.g. Shape: [BufLen, Channels])      |  |
|  | [ Sample 0 ] [ Sample 1 ] ... [ Sample N ]            |  |
|  +-------------------------------------------------------+  |
|  +------------------------------------+                     |
|  | Metadata (Write Head, Read Tail)   |                     |
|  +------------------------------------+                     |
+-------------------------------------------------------------+
          ^                                  ^
          | (Write)                          | (Read)
+-------------------+              +-------------------+
|   Producer Node   |              |  Storage Process  |
+-------------------+              +-------------------+
```

### 1. Numerical Signals (`SharedMemoryCircularBuffer`)
When a Producer captures data (e.g., IMU values, EMG signals), it writes directly into pre-allocated shared memory segments. Consumers or Storage engines read these segments without any memory copying (zero-copy), using `numpy` views. Relational integrity is enforced: if one buffer channel overflows, data writing is symmetrically truncated across all channels in that bundle to maintain perfect one-to-one temporal mapping.

### 2. Video and Audio Frames (`RawBytesSharedMemoryCircularBuffer`)
For variable-length media streams (e.g., compressed MJPEG video frames), HERMES uses a contiguous byte buffer paired with a separate index buffer. The index buffer maps index IDs one-to-one with other sensor channels and records byte offsets and lengths in the flat memory, allowing video and physiological signals to be queried synchronously.

---

## Node-Broker FSM Lifecycle

The entire lifecycle of the system—from startup, remote handshakes, and NTP-based execution, to graceful shutdown—is governed by state-machines in both the `Broker` and the `Nodes`.

### Synchronization Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant Master as Master Broker
    participant Slave as Slave Broker
    participant Node as Local Node
    
    Note over Master, Slave: Spawning Phase
    Master->>Slave: Spawn Broker & Slaves over SSH
    
    Note over Slave, Node: Local Sync Node Barrier
    Node->>Slave: Register (CMD_HELLO)
    Slave-->>Node: Ack Connection
    
    Note over Master, Slave: Sync Broker Barrier
    Slave->>Master: Check-In (CMD_HELLO)
    Master-->>Slave: Ack Connection (CMD_ACK)
    
    Note over Master, Node: Subscription Setup
    Master->>Node: Setup Subscriptions (CMD_START)
    
    Note over Master, Slave: Distributed Time Agreement
    Master->>Slave: Propose start time T = Now + 5s (CMD_START_TIME)
    
    Note over Master, Node: Start Trigger
    Node->>Slave: Query ready (CMD_IS_START)
    Slave-->>Node: Broadcast Trigger (CMD_GO)
    
    Note over Node: Running State
    Note over Node: Loop: process_data() & publish()
```

### Detailed FSM States

1.  **InitState / StartState**: Sockets are bound, background processes are spawned, and local network devices connect.
2.  **SyncNodeBarrierState**: The local Broker blocks until all local Nodes send `CMD_HELLO`.
3.  **SyncBrokerBarrierState**: Brokers exchange handshakes across the LAN.
4.  **SubscribeState**: ZeroMQ subscription maps are updated, and nodes are instructed to prepare sockets (`CMD_START`).
5.  **StartState**: The Master Broker calculates a global execution timestamp (usually `current_time + 5s`). Slaver brokers block until this NTP-aligned timestamp is reached, then release their local nodes with `CMD_GO`.
6.  **RunningState**: Steady-state execution. Sockets are polled; producers stream to memory, and pipelines process and publish.
7.  **KillState / JoinState**: Triggered by duration timeout, a CLI exit key (`Q`), or a remote signal. The Broker stops the execution loop, alerts all nodes to flush their buffers (`CMD_END`), and safely joins processes.

---

## Asynchronous Storage Backend

Disk I/O operations are inherently blocking and unpredictable. To prevent disk writes from stalling the sensing or AI processing loops, HERMES isolates all file-writing tasks into a dedicated `Storage` process:

*   **Numerical Data**: Flushed periodically to a single **hierarchical HDF5 file** in chunks. When the pre-allocated HDF5 dataset size limit is approached, the dataset size is dynamically incremented.
*   **Media Data**: Video and audio frames are popped from shared memory and piped directly into asynchronous **FFmpeg writer processes**, which encode and package them into playable MKV/MP4 or MP3 formats in real time.
*   **Decoupled Operation**: In `stream` mode, the storage process polls the circular buffers and flushes them every `stream_period_s` (e.g., 10 seconds), clearing memory back to the read tail. In `dump` mode, data is kept entirely in RAM and written as a single batch at the end.
