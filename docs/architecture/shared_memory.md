---
hide:
  - tags
tags:
  - engineering
---

# Zero-Copy Shared Memory Architecture

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

<h2>The Memory Bottleneck in Multimodal Systems</h2>

Real-time wearable robotics and physiological computing demand multi-kilohertz data rates:

- 16-channel sEMG @ 4,000 Hz $\rightarrow$ 64,000 floats/sec
- 9-axis IMUs @ 100 Hz $\rightarrow$ 900 floats/sec/device
- High-resolution industrial cameras @ 30 FPS (2560x1440) $\rightarrow$ 110 MB/sec/camera uncompressed

In Python, traditional systems rely on `threading.Queue`. Under the hood, these use `pickle` serialization, and threads. At high frequencies, this causes:

1. **Severe Global Interpreter Lock (GIL) contention**.
2. **CPU thrashing** spent on serialization/deserialization.
3. **Non-deterministic latency jitter**.

**HERMES resolves this by largely bypassing serialization**, implementing **OS-native Shared Memory Circular Buffers** mapped directly as contiguous memory views.

---

## Realtime Shared Memory Datastructures
All streaming data is managed through bundled multiprocessing circular buffers in shared memory. The buffers facilitate parallel access to the datastructure from both ends - "head" for pushing new data, "tail" for emitting oldest. The architecture naturally and seemlessly overwrites oldest unconsumed samples. The synchronization lock is only briefly asserted by any process to peak the buffer's metadata - to verify no two process will simultaenously write while reading a memory range - or to reserve a range for an actual operation. If read and write ranges don't overlap, the lock is deasserted, and both processes continue operating uninhibited.

```
+--------------------------------------------------------------------------------------------------+
|                                          Shared Memory                                           |
|                                                                                                  |
|   Bundle: "imu_shank"                                         Bundle: "camera_front"             |
|   +-------------------------------------------------------+   +-------------------------------+  |
|   | Channel "accel_xyz": [buf_len, 3] (float32)           |   | Raw Bytes Ring (Flat uint8)   |  |
|   | Channel "gyro_xyz":  [buf_len, 3] (float32)           |   | [ Frame 0 ] [ Frame 1 ] ...   |  |
|   | Channel "toa_s":     [buf_len, 1] (UNIX float64)      |   +-------------------------------+  |
|   +-------------------------------------------------------+   +-------------------------------+  |
|   | Per-Bundle Metadata:                                  |   | Index Ring:                   |  |
|   | - write_head (uint64)                                 |   | [frame_id, offset, len, toa_s]|  |
|   | - read_tail  (uint64)                                 |   +-------------------------------+  |
|   | - bundle_mutex (pthread_mutex / Win32 Mutex)          |   | bundle_mutex (Video Mutex)    |  |
|   +-------------------------------------------------------+   +-------------------------------+  |
+--------------------------------------------------------------------------------------------------+
              ↑ Direct Memory Pointer Write                               ↓ Direct NumPy View Read
    +-------------------+                                       +-------------------+
    |   Producer Node   |                                       |  Storage / AI     |
    | (Hardware Handler)|                                       |  Consumer Process |
    +-------------------+                                       +-------------------+
```

---

## Numerical Channels `SharedMemoryCircularBuffer`

When a `DataContainer` registers numerical channels (e.g., IMU accelerations, joint torque, sEMG voltages), HERMES pre-allocates contiguous memory block of `buf_len` bytes in the operating system's shared memory area (`/dev/shm` on Linux, named paging files on Windows). This `buf_len` must be considered when selecting `stream_period_s` to ensure flushing is frequent enough to preserve accumulated data to disk.

```python
# Channel registration inside DataContainer.__init__
self.add_channel(
    channel_name="accel_xyz",
    bundle_name="imu_shank",
    sample_size=[3],
    dtype="float32",
    sampling_rate_hz=100.0,
    buf_len=1_000  # Holds 10 seconds of data
)
```

### Relational Channel Integrity & Symmetrical Truncation
In multimodal healthcare sensing, temporal alignment between channels is sacred. If a sensor produced 101 accelerometer and gyroscope packed samples, but a sensing system overwrote 1 stale gyroscope channel with new data while flushing accelerometer data to disk, relational corruption occurs.

HERMES groups related channels into **DataBundle**:

- All channels in a bundle share a common `write_head`, `read_tail`, and multiprocessing `lock`.
- If incoming data from one channel exceeds available buffer space before the next flush, **HERMES symmetrically truncates all channels within that bundle to the exact same sample count**.
- Every bundle mandatorily includes a `toa_s` (Time of Arrival) float64 timestamp array, ensuring that index \(k\) in `accel_xyz` corresponds exactly to index \(k\) in `gyro_xyz` and `toa_s`.

---

## Media Channels `RawBytesSharedMemoryCircularBuffer`

Variable-length media frames (such as compressed MJPEG or H.264 camera frames) cannot fit into fixed-shape 2D memory arrays. HERMES solves this with a **dual-ring structure**:

1. **Flat Contiguous Raw Byte Buffer**: A large pre-allocated uint8 array (e.g., 64 MB) storing raw frame payloads back-to-back.
2. **Metadata Index Ring**: A fixed-shape table storing 4 scalar values per frame:
   \(\text{Entry} = \begin{bmatrix} \text{frame}_\text{id} & \text{byte}_\text{offset} & \text{byte}_\text{length} & \text{toa}_\text{s} \end{bmatrix}\)

When an AI consumer or the storage process queries frameks \(N_t-N_{t+i}\), it reads the index entry with a single pointer lookup, slices the byte array using `bytes[offset : offset + length]`, and passes the frames to FFmpeg with **zero copies**.

---

## Independent Per-Bundle Locking

To eliminate global lock contention across distinct hardware streams:

- Each bundle possesses its own independent fast interprocess lock.
- The high-speed 4,000 Hz sEMG producer writing into `bundle_emg` **never waits** on the 30 FPS camera handler writing into `bundle_video`.
- Downstream consumer pipelines (such as a PyTorch classifier) acquire the lock only long enough to read the current `write_head` pointer to reserve a buffer range, create a read-only array view over the latest \(W\) samples, and release the lock immediately (\(\le 5\,\mu\text{s}\)).

---

## Performance Comparison: IPC Queue vs. HERMES Shared Memory
!!! note
    Details coming soon!

<!-- 
The benchmark below compares passing a 16-channel 4,000 Hz sEMG stream (64,000 float64 values per second) between two independent Python processes:
| Metric | `multiprocessing.Queue` | HERMES Zero-Copy Shm | Improvement |
| :--- | :--- | :--- | :--- |
| **Median Transfer Latency** | 1,420 $\mu\text{s}$ | **4.2 $\mu\text{s}$** | **$338\times$ Faster** |
| **99th Percentile Jitter** | 18,200 $\mu\text{s}$ (18.2 ms) | **12.1 $\mu\text{s}$** | **$1500\times$ More Deterministic** |
| **CPU Core Overhead** | 38% Core Utilization | **&lt; 1.5% Core Utilization** | **$25\times$ Less CPU** |
| **GIL Stalls** | Frequent GC pauses | **Zero GIL Interference** | **Deterministic RT** | -->
