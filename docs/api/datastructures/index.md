# Datastructures Package Overview

The `hermes.datastructures` package contains high-performance, low-overhead data structures designed for zero-copy, multi-process streaming. They form the underlying storage of the `DataContainer` class and enable zero-copy transfers between sensing and writing processes.

---

## Datastructures

*   **[Shared Memory Circular Buffer](shared_memory.md)**: A lock-free, zero-copy FIFO circular buffer pre-allocated in OS shared memory. It exposes data directly as a NumPy array view, allowing fast numeric operations and eliminating Python serialization overhead.
*   **[Raw Bytes Shared Memory Circular Buffer](shared_memory.md#hermes.datastructures.shared_memory.RawBytesSharedMemoryCircularBuffer)**: A custom extension of the circular buffer designed to handle variable-length flat bytes (e.g., compressed MJPEG camera frames). It utilizes a contiguous byte buffer paired with a synchronised index buffer that records frame offsets and byte sizes.
*   **[Cache](cache.md)**: A lightweight caching data structure for storing temporal key-value pairs.
*   **[FIFO](fifo.md)**: A high-speed, thread-safe First-In-First-Out queue designed for inter-thread and inter-process message coordination.
