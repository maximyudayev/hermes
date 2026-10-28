# Storage Engine & Buffer Allocation

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Systems Engineering</span>
  <span class="role-pill role-pill-safety">Zero-Stall I/O</span>
</div>

## Non-Blocking, Out-of-Band Data Persistence

Writing multi-channel high-frequency biomedical data to disk is inherently dangerous in real-time systems. Solid-state drive (SSD) write bursts, filesystem metadata journaling, and operating system page cache flushes introduce unpredictable I/O pauses ranging from **10 ms to over 800 ms**.

If sensor ingestion loops or AI control pipelines were to write directly to disk, these I/O stalls would drop incoming sensor packets, compromise control stability, and trigger catastrophic failure in active prostheses or exoskeletons.

**HERMES eliminates I/O stalls by isolating all disk persistence into an independent, concurrent background `Storage` process.**

---

## The Collaborative Storage Architecture

```mermaid
flowchart TB
    subgraph ProducerProc ["Producer / Pipeline Node Process"]
        direction TB
        HW["Hardware Sensor Loop<br/>(e.g., 2000 Hz sEMG)"]
        HeadPtr["write_head Pointer"]
        HW -->|"Lock Mutex & Write"| HeadPtr
    end

    subgraph SharedMem ["Shared Memory Segment (RAM)"]
        direction TB
        RingBuf[("[Sample 0] [Sample 1] ... [Sample N]")]
        Mutex{{"Per-Bundle Mutex"}}
        HeadPtr -.->|"Direct Write"| RingBuf
    end

    subgraph StorageProc ["Storage Background Process"]
        direction TB
        Timer["Periodic Flush Trigger<br/>(flush_period_s = 5.0 s)"]
        TailPtr["read_tail Pointer"]
        AsyncQueue["AsyncIO I/O Task Queue"]
        H5Worker["HDF5 Aligned Writer<br/>(Dynamic Dataset Resizing)"]
        FFmpegWorker["FFmpeg Subprocess Pipe<br/>(MKV / MP4 Encoder)"]
        
        Timer -->|"1. Acquire Mutex"| Mutex
        RingBuf -->|"2. Read Slice"| TailPtr
        TailPtr -->|"3. Release Mutex (sub-10 µs)"| Mutex
        TailPtr -->|"4. Push Memory Slice"| AsyncQueue
        AsyncQueue --> H5Worker
        AsyncQueue --> FFmpegWorker
    end

    H5Worker --> DiskH5[("sensor_data.hdf5<br/>(Structured Arrays)")]
    FFmpegWorker --> DiskMKV[("video_camera.mkv<br/>(H.264 / MJPEG)")]
```

---

## 1. Principles of Collaborative Operation

The `Producer` node process and the `Storage` background process run in separate OS process spaces, cooperating over the same shared memory ring buffer:

1. **Deterministic Lock Acquisition**: When the periodic flush timer fires (e.g., every 5 seconds), the `Storage` process acquires the bundle's mutex.
2. **Instant Slice Sizing**: It compares the `write_head` with the current `read_tail`. Slices are verified for atomic relational integrity across all bundled channels.
3. **Immediate Lock Release**: The storage process copies or memory-maps the pending slice into its local I/O queue and updates the `read_tail`. **The bundle lock is held for less than $10\,\mu\text{s}$**, ensuring the high-speed sensor capture loop never misses a single cycle.
4. **AsyncIO Offloaded Disk Flush**: The actual heavy lifting—compressing chunks, resizing HDF5 dataset dimensions, and flushing OS buffers—occurs asynchronously on background threads without touching real-time loops.

---

## 2. Dynamic HDF5 Chunk Resizing

Traditional HDF5 datasets require a fixed size upfront. In clinical trials of unpredictable duration, this poses two risks:

- Pre-allocating an enormous file wastes gigabytes of disk space and creates sparse file corruption risks.
- Allocating too small causes crashes when the experiment runs longer than expected.

HERMES utilizes **extensible HDF5 chunked datasets** (`maxshape=(None, ...)`):

- Data is written in optimized contiguous chunks (e.g., blocks of 1,000 samples).
- When the current dataset boundary is approached, HERMES dynamically increments the dataset dimension on the fly.
- Timestamps (`toa_s`) are indexed alongside numerical channels, allowing random-access time slicing during post-hoc analysis.

---

## 3. Buffer Allocation & Sizing Formula

The most critical parameter configured in your experiment YAML is the relationship between the sensor's sampling rate, the shared memory buffer length (`buf_len`), and the flush period (`flush_period_s`).

To guarantee zero buffer overflows, the shared memory buffer length **must satisfy the sizing formula**:

$$\text{BufLen} \ge \left\lceil f_s \times (T_{\text{flush}} + T_{\text{jitter}}) \right\rceil \times S_{\text{margin}}$$

Where:

- $f_s$: Sensor sampling rate in Hertz (e.g., 2,000 Hz).
- $T_{\text{flush}}$: Configured storage flush interval in seconds (e.g., 5.0 s).
- $T_{\text{jitter}}$: Worst-case OS disk write latency / filesystem stall margin (typically 2.0 s).
- $S_{\text{margin}}$: Safety headroom multiplier ($\ge 2.0$ for double-buffering protection).

### Concrete Buffer Sizing Guide:

| Sensor Type | Sampling Rate ($f_s$) | Flush Period ($T_{\text{flush}}$) | Minimum Recommended `buf_len` | RAM Footprint (16 Channels) |
| :--- | :--- | :--- | :--- | :--- |
| **Movella DOTs IMU** | 100 Hz | 5.0 s | **1,500 samples** | $\approx 140\,\text{KB}$ |
| **Cometa sEMG** | 2,000 Hz | 5.0 s | **28,000 samples** | $\approx 3.6\,\text{MB}$ |
| **TMSi SAGA (High-Res EEG)** | 4,000 Hz | 2.0 s | **32,000 samples** | $\approx 8.2\,\text{MB}$ |
| **Basler Camera (1080p Video)** | 120 FPS | 2.0 s | **600 frames** (Index Ring) + 128 MB Raw Byte Ring | $\approx 130\,\text{MB}$ |

!!! warning "What Happens If `buf_len` Is Too Small?"
    If `buf_len` is configured smaller than $f_s \times T_{\text{flush}}$, the write head will lap the read tail before the background storage process can drain the memory. HERMES detects this condition, flags an overflow warning, and safely advances the read tail, preventing memory corruption at the cost of dropped historical frames. Always provide at least $2\times$ headroom!
