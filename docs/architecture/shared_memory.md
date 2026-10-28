# Zero-Copy Shared Memory Architecture

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Systems Engineering</span>
  <span class="role-pill role-pill-safety">Deterministic IPC</span>
</div>

## The Memory Bottleneck in Multimodal Bio-Robotics

Real-time wearable robotics and physiological computing demand multi-kilohertz data rates:
* 16-channel sEMG @ 2,000 Hz $\rightarrow$ 32,000 floats/sec
* Dual 6-axis IMUs @ 100 Hz $\rightarrow$ 1,200 floats/sec
* High-speed industrial camera @ 120 FPS (1920x1080) $\rightarrow$ 248 MB/sec uncompressed

In Python, traditional multiprocessing communication relies on `multiprocessing.Queue` or `Pipe`. Under the hood, these use `pickle` serialization, kernel space context switches, and socket writes. At high frequencies, this causes:
1. **Severe GIL (Global Interpreter Lock) contention**.
2. **CPU thrashing** spent purely on serialization/deserialization.
3. **Non-deterministic latency jitter** exceeding 15–50 ms.

**HERMES resolves this by bypassing serialization entirely**, implementing **POSIX / OS-native Shared Memory Circular Buffers** mapped directly as contiguous `numpy` array views.

---

## Bundled Memory Ring Architecture

```
+-------------------------------------------------------------------------------------------------+
|                                    SharedMemory Segment                                         |
|                                                                                                 |
|   Bundle: "imu_shank"                                         Bundle: "camera_front"            |
|   +-------------------------------------------------------+   +-------------------------------+ |
|   | Channel "accel_xyz": [BufLen, 3] (float64)            |   | Raw Bytes Ring (Flat uint8)   | |
|   | Channel "gyro_xyz":  [BufLen, 3] (float64)            |   | [ Frame 0 ] [ Frame 1 ] ...   | |
|   | Channel "toa_s":     [BufLen, 1] (Epoch float64)      |   +-------------------------------+ |
|   +-------------------------------------------------------+   +-------------------------------+ |
|   | Per-Bundle Metadata:                                  |   | Index Ring:                   | |
|   | - write_head (uint64)                                 |   | [frame_id, offset, len, toa_s]| |
|   | - read_tail  (uint64)                                 |   +-------------------------------+ |
|   | - bundle_mutex (pthread_mutex / Win32 Mutex)          |   | bundle_mutex (Video Mutex)    | |
|   +-------------------------------------------------------+   +-------------------------------+ |
+-------------------------------------------------------------------------------------------------+
          ^                                                                     ^
          | Direct Memory Pointer Write                                         | Direct NumPy View Read
+-------------------+                                                 +-------------------+
|   Producer Node   |                                                 |  Storage / AI     |
| (Hardware Handler)|                                                 |  Consumer Process |
+-------------------+                                                 +-------------------+
```

---

## 1. Numerical Channels: `SharedMemoryCircularBuffer`

When a `DataContainer` registers numerical channels (e.g., IMU accelerations, joint torque, sEMG voltages), HERMES pre-allocates contiguous memory blocks in the operating system's shared memory area (`/dev/shm` on Linux, named paging files on Windows).

```python
# Channel registration inside DataContainer.__init__
self.add_channel(
    channel_name="accel_xyz",
    bundle_name="imu_shank",
    sample_size=[3],
    dtype="float64",
    sampling_rate_hz=100.0,
    buf_len=1000  # Holds 10 seconds of data
)
```

### Relational Channel Integrity & Symmetrical Truncation
In multimodal clinical trials, temporal alignment between channels is sacred. If an accelerometer channel produces 101 samples while the gyroscope channel on the same chip produces 100 samples, relational corruption occurs.

HERMES groups related channels into **Bundles**:
* All channels in a bundle share a common `write_head` and `read_tail`.
* If incoming data from one channel exceeds available buffer space before the next flush, **HERMES symmetrically truncates all channels within that bundle to the exact same sample count**.
* Every bundle mandatorily includes a `toa_s` (Time of Arrival) float64 timestamp array, ensuring that index $k$ in `accel_xyz` corresponds exactly to index $k$ in `gyro_xyz` and `toa_s`.

---

## 2. Media Channels: `RawBytesSharedMemoryCircularBuffer`

Variable-length media frames (such as compressed MJPEG or H.264 camera frames) cannot fit into fixed-shape 2D arrays. HERMES solves this with a **dual-ring structure**:

1. **Flat Contiguous Byte Buffer**: A large pre-allocated uint8 array (e.g., 64 MB) storing raw frame payloads back-to-back.
2. **Metadata Index Ring**: A fixed-shape table storing 4 scalar values per frame:
   $$\text{Entry} = \begin{bmatrix} \text{frame\_id} & \text{byte\_offset} & \text{byte\_length} & \text{toa\_s} \end{bmatrix}$$

When an AI consumer or the storage process queries frame $N$, it reads the index entry with a single pointer lookup, slices the byte array using `bytes[offset : offset + length]`, and passes the frame to FFmpeg or OpenCV with **zero buffer copies**.

---

## 3. Independent Per-Bundle Locking

To eliminate global lock contention across distinct hardware streams:
* Each bundle possesses its own independent fast lock (`pthread_mutex` or inter-process lock).
* The high-speed 2,000 Hz sEMG producer writing into `bundle_emg` **never waits** on the 30 FPS camera handler writing into `bundle_video`.
* Downstream consumer pipelines (such as a PyTorch gait classifier) acquire the lock only long enough to read the current `write_head` pointer, create a read-only NumPy array view over the latest $W$ samples, and release the lock immediately ($\le 5\,\mu\text{s}$).

---

## Performance Comparison: IPC Queue vs. HERMES Shared Memory

The benchmark below compares passing a 16-channel 2,000 Hz sEMG stream (32,000 float64 values per second) between two independent Python processes:

| Metric | `multiprocessing.Queue` | HERMES Zero-Copy Shm | Improvement |
| :--- | :--- | :--- | :--- |
| **Median Transfer Latency** | 1,420 $\mu\text{s}$ | **4.2 $\mu\text{s}$** | **$338\times$ Faster** |
| **99th Percentile Jitter** | 18,200 $\mu\text{s}$ (18.2 ms) | **12.1 $\mu\text{s}$** | **$1500\times$ More Deterministic** |
| **CPU Core Overhead** | 38% Core Utilization | **&lt; 1.5% Core Utilization** | **$25\times$ Less CPU** |
| **GIL Stalls** | Frequent GC pauses | **Zero GIL Interference** | **Deterministic RT** |
