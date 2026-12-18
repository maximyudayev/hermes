---
hide:
  - tags
tags:
  - engineering
---

# Async I/O Storage Engine & Buffer Allocation

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

<h2>Non-Blocking, Out-of-Band Data Persistence</h2>

Writing multi-channel high-frequency multimodal data to disk is inherently bottlenecking in real-time systems. Solid-state drive (SSD) write bursts, filesystem metadata journaling, thread scheduling, and operating system page cache flushes introduce unpredictable I/O pauses ranging from **10 ms to over 800 ms**.

If sensor ingestion loops or AI control pipelines were to write directly to disk, these inconsistent I/O stalls would drop incoming sensor packets, compromise control stability, and trigger failures in closed-loop systems.

HERMES eliminates I/O stalls by isolating all disk persistence into an independent, concurrent `Storage` coroutines that offload asynchronous I/O from the CPU.

---

## The Asynchronous I/O `Storage` Architecture

```mermaid
flowchart TB
    subgraph ProducerProc ["Producer / Pipeline Node"]
        direction TB
        HW["Sensor / Algorithm<br/>(e.g., 2000 Hz sEMG)"]
    end

    subgraph SharedMem ["Shared Memory Circular Buffer"]
        direction LR
        Mutex{{"Per-Bundle Lock"}}
        subgraph Pointers
            direction TB
            HeadPtr["write_head Pointer"]
            TailPtr["read_tail Pointer"]
        end
        RingBuf[("[Sample 0] [Sample 1] ... [Sample N]")]
        HW -->|"A.1. Lock Metadata"| Mutex
        HW -->|"A.2. Reserve Write Region"| HeadPtr
        HW -->|"A.3. Direct Write Sample(s)"| RingBuf
    end

    subgraph StorageProc ["Storage Background Process"]
        direction TB
        Timer["Periodic Flush<br/>(stream_period_s = 5.0 s)"]
        AsyncQueue["AsyncIO I/O Task Queue"]
        H5Worker["HDF5 Writer<br/>(Directed Graph Schema)"]
        FFmpegWorker["FFmpeg Subprocess<br/>(MKV / MP4 Encoder)"]
        Timer -->|"B.1. Lock Metadata"| Mutex
        Timer -->|"B.2. Reserve Read Region"| TailPtr
        RingBuf -->|"B.3. Direct Read Slice"| AsyncQueue
        AsyncQueue --> H5Worker
        AsyncQueue --> FFmpegWorker
    end

    H5Worker --> DiskH5[("*.hdf5<br/>(Structured Arrays)")]
    FFmpegWorker --> DiskMKV[("*.mkv<br/>(H.264 / MJPEG)")]
```

---

## Principles of Collaborative Operation

The `Producer` node process and the `Storage` background process run in separate OS process spaces, cooperating over the same shared memory ring buffer:

1. **Deterministic Lock Acquisition**: When the periodic flush timer fires (e.g., every 5 seconds), the `Storage` process acquires the bundle's mutex.
2. **Instant Slice Sizing**: It compares the `write_head` with the current `read_tail`. Slices are verified for atomic relational integrity across all bundled channels.
3. **Immediate Lock Release**: The storage process reserves the memory-mapped pending slice into its local I/O queue and updates the `read_tail` to indicate reservation. **The bundle lock is held for less than $10\,\mu\text{s}$**, ensuring the high-speed sensor capture loop never misses a single cycle.
4. **AsyncIO Offloaded Disk Flush**: The actual heavy lifting - compressing chunks, resizing HDF5 dataset dimensions, and flushing OS buffers - occurs asynchronously on background coroutines.

---

## Dynamic HDF5 Chunk Resizing

Traditional HDF5 datasets require a fixed size upfront. In streaming applications, this poses two risks:

- Pre-allocating an enormous file wastes gigabytes of disk space and creates sparse file corruption risks.
- Allocating too small causes crashes when the experiment runs longer than expected.

HERMES utilizes **extensible HDF5 chunked datasets** (`maxshape=(None, ...)`):

- Data is written in optimized contiguous chunks (e.g., blocks of 1,000 samples).
- When the current dataset boundary is approached, HERMES dynamically increments the dataset dimension on the fly.
- Timestamps (`toa_s`) are indexed alongside numerical channels, allowing random-access time slicing during post-hoc analysis.

---

## Buffer Allocation & Sizing Formula

The most critical parameter configured in your experiment YAML is the relationship between the sensor's sampling rate, the shared memory buffer length (`buf_len`), and the flush period (`stream_period_s`).

To guarantee zero buffer overflows, the shared memory buffer length **must satisfy the sizing formula**:

$$\text{BufLen} \ge \left\lceil f_s \times (T_{\text{flush}} + T_{\text{jitter}}) \right\rceil \times S_{\text{margin}}$$

Where:

- $f_s$: Sensor sampling rate in Hertz (e.g., 2,000 Hz).
- $T_{\text{flush}}$: Configured storage flush interval in seconds (e.g., 5.0 s).
- $T_{\text{jitter}}$: Worst-case OS disk write latency / filesystem stall margin (typically 2.0 s).
- $S_{\text{margin}}$: Safety headroom multiplier ($\ge 2.0$ for double-buffering protection).

### Buffer Sizing Guide

| Sensor Type | # Channels | Sampling Rate ($f_s$) | Flush Period ($T_{\text{flush}}$) | Minimum Recommended `buf_len` | RAM Footprint |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Movella DOTs IMU** | 5 | 100 Hz (float32) | 5.0 s | **1,000 samples/device** | $\approx 180\,\text{KB}$ |
| **Cometa sEMG** | 8 | 2,000 Hz (float16) | 5.0 s | **20,000 samples/device** | $\approx 320\,\text{KB}$ |
| **TMSi SAGA (ECG)** | - | 4,000 Hz (float16) | 5.0 s | **40,000 samples** | $\approx 80\,\text{KB}$ |
| **Basler Camera (1440p BayerRG8)** | 1 | 30 FPS (uint8) | 5.0 s | **300 frames/device** | $\approx 1\,\text{GB}$ |

!!! warning "What Happens If `buf_len` Is Too Small?"
    If `buf_len` is configured smaller than $f_s \times T_{\text{flush}}$, the write head will lap the read tail before the background storage process can drain the memory. HERMES detects this condition, flags an overflow warning, and safely advances the read tail, preventing memory corruption at the cost of dropped historical frames. Always provide at least $2\times$ headroom!
