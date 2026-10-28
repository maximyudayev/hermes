# Base Package Overview

The `hermes.base` package contains the core components that drive the HERMES middleware framework. It establishes the FSM abstractions, data container primitives, local storage, and the broker management layer.

---

## Component Abstractions

*   **[Broker](broker.md)**: Coordinates the local and remote lifecycle of nodes. It manages local subprocess setup, distributed NTP time agreement, and relays real-time ZeroMQ message packets.
*   **[Data Container](data_container.md)**: A high-performance, thread-safe memory manager. It encapsulates multiple channels within data bundles and wraps underlying shared memory circular buffers into Numpy array views for zero-copy transfers.
*   **[Storage](storage.md)**: Runs in a dedicated background process. It flushes numerical sensor data from containers to HDF5 files and media frames to FFmpeg pipes (generating MP4/MKV/MP3 outputs) without blocking real-time acquisition.
*   **[Delay Estimator](delay_estimator.md)**: A measurement utility used inside nodes to estimate propagation latencies of physical devices.
*   **[State Interface](index.md#hermes.base.state_interface)**: Defines the common interface for Finite State Machine (FSM) structures.

---

## ::: hermes.base.state_interface
