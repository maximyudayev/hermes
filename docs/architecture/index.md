# System Architecture

HERMES is designed as a developer-friendly, lightweight framework for low-latency, high-throughput, synchronized multimodal sensing and edge AI processing in healthcare applications. It runs cross-platform on desktop and embedded devices (e.g. NVIDIA Jetson, LattePanda, Raspberry Pi).

The architectural goal is a modular pipeline with out-of-the-box integrations with popular commercial sensors and AI processing toolkits, which can be used to quickly build reliable large healthcare data collections and realtime wearable medical devices.   

HERMES combines **multiprocessing**, **zero-copy shared memory** datastructures, **distributed heterogeneous communication** and **hardware acceleration**. Real-world clinical and free-living deployments, alongside technical benchamrks, provide evidence of HERMES ability to compound the HealthTech R&D speed in modestly sized teams.

```mermaid
flowchart TB
    subgraph Sensing ["Multimodal Bio-Sensing"]
        sEMG["Delsys sEMG\n(4000 Hz)"]
        IMU["MVN Analyze / Xsens\n(60 Hz)"]
        CAM["Basler Cameras\n(120 FPS Video)"]
        BIO["TMSi EEG / ECG\n(1000 Hz)"]
    end

    subgraph Core ["HERMES Edge Engine"]
        SHM["Zero-Copy Shared Memory\nLockable Bundled Rings"]
        AI["Edge AI Pipeline\n(PyTorch / Heuristic Control)"]
        HDF5[("Continuous HDF5 & MKV\nPeriodic Aligned Flush")]
    end

    subgraph Actuation ["Realtime Clinical Intervention"]
        EXO["Robotic Exoskeleton\n(Torque Assistance)"]
        FOG["Parkinson's Cueing\n(Acoustic / Somatosensory)"]
        FES["Neurostimulation / FES"]
    end

    Sensing -->|Isolated Handler Process| SHM
    SHM -->|Zero-Copy Views| AI
    SHM -->|Async Offload| HDF5
    AI -->|Sub-20ms Decision| Actuation
```

---

## High-Level Topology

A HERMES experiment is orchestrated across one or more networked host devices (e.g., a wearable companion, an edge GPU server, a motion capture laptop).

```mermaid
flowchart TB
    subgraph MasterHost ["Master Host"]
        direction TB
        MS["Storage Process"]
        MN1["Node 1: Producer"]
        MN2["Node 2: Pipeline"]
        MB["Master Broker"]

        MS <-->|Shared Memory| MN1 & MN2
        MN1 -->|ZMQ Localhost| MB
        MN2 <-->|ZMQ Localhost| MB
    end

    subgraph SlaveHost ["Slave Host"]
        direction TB
        SS["Storage Process"]
        SN1["Node 3: Producer"]
        SB["Slave Broker"]

        SS <-->|Shared Memory| SN1
        SN1 -->|ZMQ Localhost| SB
    end

    MB <==>|ZMQ LAN| SB
```

*   **Master Broker**: The central orchestrator. It parses the global experiment configuration, automatically logs into slave hosts via SSH to spawn their respective brokers, manages network-wide synchronization, and broadcasts global experiment triggers (start/stop).
*   **Slave Broker**: Runs on auxiliary hosts. They launch local nodes, synchronize their startup state, and peer with the master broker over the (W)LAN.
*   **ZMQ Middleware**: Facilitates cross-host communication. Sockets are used exclusively for small control messages, metadata, or network streams. Large local data transfers bypass sockets entirely.
*   **FFmpeg Adapter**: Encodes video and audio streams from sensors in separate processes. Exposes live data from device-attached audio and video cameras (e.g. integrated/USB microphones/web cameras).

---

## Multiprocessing & Zero-Copy Memory Model

To prevent contention and ensure real-time performance, every `Node` (sensor, actuator, algorithm, device) and `Storage` files writer are parallelized into **separate OS process**. 

Data is accessed concurrently via thread-safe **Shared Memory Circular Buffers** of the shared **DataContainer** objects. Groups of data channels arriving together from a sensor (e.g. 9-DOF IMU data + orientation) are packed in a single RWLock-protected **DataBundle** to ensure alignment between channels during file I/O. Depending on the `Node`, a **DataContainer** may contain multiple **DataBundle**, accessed in parallel by `Node` and `Storage`.

```
+-------------------------------------------------------------+
|                       Shared Memory                         |
|  +-------------------------------------------------------+  |
|  | Circular Buffer (e.g. Shape: [buf_len, channels])     |  |
|  | [ Sample 0 ] [ Sample 1 ] ... [ Sample N ]            |  |
|  +-------------------------------------------------------+  |
|  +-------------------------------------------------------+  |
|  | Metadata (Write Head, Read Tail, Per-bundle Lock)     |  |
|  +-------------------------------------------------------+  |
+-------------------------------------------------------------+
             ↑ (Write)                           ↓ (Read)
   +-------------------+               +-------------------+
   |       Node        |               |  Storage Process  |
   +-------------------+               +-------------------+
```

### 1. Numerical Signals (`SharedMemoryCircularBuffer`)
When a Producer captures data (e.g., IMU values, EMG signals), it writes directly into pre-allocated shared memory segments. Consumers or Storage engines read these segments without any memory copying (zero-copy), using `numpy` views. Relational integrity is enforced: if one buffer channel overflows, data writing is symmetrically truncated across all channels in that bundle to maintain perfect one-to-one temporal mapping.

### 2. Video and Audio Frames (`RawBytesSharedMemoryCircularBuffer`)
For variable-length media streams (e.g., compressed MJPEG video frames), HERMES uses a contiguous byte buffer paired with a separate index buffer. The index buffer maps index IDs one-to-one with other sensor channels and records byte offsets and lengths in the flat memory, allowing video and physiological signals to be queried synchronously.

---

## Node-Broker FSM Lifecycle

The entire lifecycle of the system - from startup, remote and local handshakes, and continuously synchronized execution, to graceful shutdown - is governed by deterministic state-machines in both the `Broker` and the `Nodes`.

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
4.  **SubscribeState**: ZeroMQ subscription maps are updated, and nodes are instructed to prepare sockets (`CMD_START`) - data is streamed, but none is yet saved.
5.  **StartState**: The Master Broker calculates a global execution timestamp (usually `current_time + 5s`). Slaver brokers block until this NTP-aligned timestamp is reached, then release their local nodes with `CMD_GO` - all nodes are instructed to begin keeping data.
6.  **RunningState**: Steady-state execution. Sockets are polled; producers capture sensors data and stream to memory, and pipelines process and publish outputs down the pipeline.
7.  **KillState / JoinState**: Triggered by duration timeout, a CLI exit key (`Q`) of the master broker, or a remote signal. The Broker stops the execution loop, alerts all nodes to flush their buffers (`CMD_END`), and safely joins processes.

---

## Asynchronous Storage Background Process

Disk I/O operations (video/audio encoding, sensors data flushing) are inherently blocking and unpredictable due to OS scheduling. To prevent disk writes from stalling the sensing or AI processing loops, HERMES isolates all file-writing tasks into a dedicated `Storage` process and offloads to hardware for concurrent I/O:

*   **Numerical Data**: Flushed periodically to a single **hierarchical HDF5 file** in chunks. When the pre-allocated HDF5 dataset size limit is approached, the dataset size on disk is dynamically expanded.
*   **Media Data**: Video and audio frames are popped from shared memory and piped directly into asynchronous **FFmpeg writer processes**, which encode and package them into playable MKV/MP4 or MP3 formats in real time.
*   **Decoupled Operation**: In `stream` mode, the storage process polls the circular buffers and flushes them every `stream_period_s` (e.g., 10 seconds), clearing memory back to the read tail. In `dump` mode, data is kept entirely in RAM and written as a single batch at the end (this is not recommended because you won't be able to collect data for long before running out of RAM).
