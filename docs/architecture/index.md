---
hide:
  - tags
tags:
  - engineering
---

# System Architecture

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

HERMES is designed as a developer-friendly, lightweight framework for low-latency, high-throughput, synchronized multimodal sensing and edge AI processing in healthcare applications. It runs cross-platform on desktop and embedded devices (e.g. NVIDIA Jetson, LattePanda, Raspberry Pi).

The architectural goal is a modular pipeline with out-of-the-box integrations with popular commercial sensors and AI processing toolkits, which can be used to quickly build reliable large healthcare data collections and realtime wearable medical devices.   

HERMES combines **multiprocessing**, **zero-copy shared memory** data structures, **distributed heterogeneous communication** and **hardware acceleration**. Real-world clinical and free-living deployments, alongside technical benchmarks, demonstrate HERMES's ability to accelerate HealthTech R&D in modestly sized teams.

```mermaid
flowchart TB
    subgraph Sensing ["Diverse Modalities"]
        IMU["Xsens MVN Analyze\n(60 Hz)"]
        sEMG["Delsys Trigno sEMG\n(4370 Hz)"]
        CAM["Basler Video Cameras\n(30 Hz)"]
        BIO["TMSi EEG / ECG\n(1000 Hz)"]
    end
    subgraph Node1 ["HERMES Producer"]
        SHM1["Zero-Copy Shared Memory\nRing Buffers"]
        HDF51[("Continuous HDF5 & MKV\nPeriodic Flush")]
    end
    subgraph Node2 ["HERMES Pipeline"]
        SHM2["Zero-Copy Shared Memory\nRing Buffers"]
        AI["Edge AI Pipeline\n(PyTorch)"]
        HDF52[("Continuous HDF5 & MKV\nPeriodic Flush")]
    end
    subgraph Actuation ["Wearable Systems"]
        EXO["Robotic Exoskeleton\n(Torque Assistance)"]
        FOG["Parkinson's FOG Cueing\n(Acoustic / Somatosensory)"]
    end

    Sensing -->|"Interface\n(SDK / Protocol / Socket)"| SHM1
    SHM1 -->|Async I/O| HDF51
    SHM1 -->|ZMQ| SHM2
    SHM2 -->|Async I/O| HDF52
    SHM2 --> AI
    AI -->|Realtime Intervention| Actuation
```

---

## High-Level Topology

A HERMES experiment is orchestrated across one or more networked host devices (e.g., a wearable companion, an edge GPU server, a motion capture laptop).

```mermaid
flowchart TB
    subgraph MasterHost ["Master Host"]
        direction TB
        MB["Master Broker"]
        MN1["Node 1: Producer"]
        MN2["Node 2: Pipeline"]
        MS["Storage Process"]

        MN1 -->|ZMQ Localhost| MB
        MN2 <-->|ZMQ Localhost| MB
        MS <-->|Shared Memory| MN1 & MN2
    end

    subgraph SlaveHost ["Slave Host"]
        direction TB
        SB["Slave Broker"]
        SN1["Node 3: Producer"]
        SS["Storage Process"]

        SN1 -->|ZMQ Localhost| SB
        SS <-->|Shared Memory| SN1
    end

    MB <==>|ZMQ LAN| SB
```

* **Master Broker**: The central orchestrator. It parses the global experiment configuration, automatically logs into slave hosts via SSH to spawn their respective brokers, manages network-wide synchronization, and broadcasts global experiment triggers (start/stop).
* **Slave Broker**: Runs on auxiliary hosts. They launch local nodes, synchronize their startup state, and peer with the master broker over the (W)LAN.
* **ZMQ Middleware**: Facilitates cross-host communication. Sockets are used exclusively for small control messages, metadata, or network streams. Large local data transfers bypass sockets entirely.
* **FFmpeg Adapter**: Encodes video and audio streams from sensors in separate processes. Exposes live data from device-attached audio and video cameras (e.g. integrated/USB microphones/web cameras).

---

## Multiprocessing & Zero-Copy Shared Memory

To prevent contention and ensure real-time performance, every `Node` (sensor, actuator, algorithm, device) and `Storage` files writer are parallelized into **separate OS process**. 

Data is accessed concurrently via multiprocess-safe **SharedMemoryCircularBuffer** of the shared **DataContainer** objects. Groups of data channels arriving together from a sensor (e.g. 9-DOF IMU data + orientation) are packed in a single RWLock-protected **DataBundle** to ensure alignment between channels during file I/O. Depending on the `Node`, a **DataContainer** may contain multiple **DataBundle**, accessed in parallel by `Node` and `Storage`.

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

### Numerical Signals
When a Producer captures data (e.g., IMU values, EMG signals), it writes directly into pre-allocated shared memory segments `SharedMemoryCircularBuffer`. Consumers or Storage engines read these segments without any memory copying (zero-copy), using `numpy` views. Relational integrity is enforced: if one buffer channel overflows, data writing is symmetrically truncated across all channels in that bundle to maintain perfect one-to-one temporal mapping.

### Video and Audio Frames
For media streams of variable-length samples (e.g., compressed MJPEG video frames), HERMES uses a contiguous byte buffer paired with a separate index buffer `RawBytesSharedMemoryCircularBuffer`. The index buffer maps index IDs one-to-one with other sensor channels and records byte offsets and lengths in the flat memory, allowing video and physiological signals to be queried synchronously.

---

## Node-Broker FSM Lifecycle

The entire lifecycle of the system - from startup, remote and local handshakes, and continuously synchronized execution, to graceful shutdown - is governed by deterministic state-machines in both the `Broker` and the `Nodes`.

### Synchronization Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Master as Master Device
    participant Slave as Slave Device

    User->>+Master: Launch HERMES

    Note over Master, Slave: SSH Connection
    Master->>+Slave: Spawn Brokers

    create participant Node@{ "type" : "queue" } as Sensor Node
    Slave->>Node: Spawn Local Nodes

    create participant Api@{ "type" : "boundary" } as Sensor Interface
    Node->>Api: Connect Sensor
    Api-->>Node: Success
    Node-->>Slave: Register [CMD_HELLO]
    Slave-->>Master: Check-in [CMD_BROKER_READY]
    Master-->>Slave: Acknowledge [CMD_ACK]

    Note over Master, Node: Exchange Subscriptions
    Master->>Slave: Negotiate Start [CMD_START_TIME]

    Note over Master, Node: Synchronous Distributed Start
    Slave->>Node: Trigger Start [CMD_GO]

    loop Until "Shift+Q"
        Master-->Api: Collect and Exchange Data
    end

    User->>Master: "Shift + Q"
    Master->>Slave: [CMD_KILL]
    Slave->>Node: [CMD_KILL]
    Node->>Api: Disconnect

    destroy Api
    Api-->>Node: Closed

    Node-->>Slave: [CMD_EXIT]
    destroy Node
    Slave-->>Node: [CMD_BYE]

    Slave-->>-Master: [CMD_BYE]
    Master-->>-User: Experiment Ended
```

### Detailed FSM States

1. **InitState / StartState**: Sockets are bound, background processes are spawned, and local network devices connect.
2. **SyncNodeBarrierState**: The local Broker blocks until all local Nodes send `CMD_HELLO`.
3. **SyncBrokerBarrierState**: Brokers exchange handshakes across the LAN.
4. **SubscribeState**: ZMQ subscription maps are updated, and nodes are instructed to prepare sockets (`CMD_START`) - data is streamed, but none is yet saved.
5. **StartState**: The Master Broker calculates a global execution timestamp (usually `current_time + 5s`). Slaver brokers block until this NTP-aligned timestamp is reached, then release their local nodes with `CMD_GO` - all nodes are instructed to begin keeping data.
6. **RunningState**: Steady-state execution. Sockets are polled; producers capture sensors data and stream to memory, and pipelines process and publish outputs down the pipeline.
7. **KillState / JoinState**: Triggered by duration timeout, a CLI exit key (`Shift+Q`) of the master broker, or a remote signal. The Broker stops the execution loop, alerts all nodes to flush their buffers (`CMD_END`), and safely joins processes.

---

## Asynchronous Storage Background Process

Disk I/O operations (video/audio encoding, sensors data flushing) are inherently blocking and unpredictable due to OS scheduling. To prevent disk writes from stalling the sensing or AI processing loops, HERMES isolates all file-writing tasks into a dedicated `Storage` process and offloads to hardware for concurrent I/O:

* **Numerical Data**: Flushed periodically to a single **hierarchical HDF5 file** in chunks. When the pre-allocated HDF5 dataset size limit is approached, the dataset size on disk is dynamically expanded.
* **Media Data**: Video and audio frames are popped from shared memory and piped directly into asynchronous **FFmpeg writer processes**, which encode and package them into playable MKV/MP4 or WAV/MP3 files in real time.
* **Decoupled Operation**: In `stream` mode, the storage process polls the circular buffers and flushes them every `stream_period_s` (e.g., 10 seconds), clearing memory back to the read tail. In `dump` mode, data is kept entirely in RAM and written as a single batch at the end (this is not recommended because you won't be able to collect data for long before running out of RAM).
