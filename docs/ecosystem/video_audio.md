---
hide:
  - tags
tags:
  - clinical
  - engineering
---

# Video & Audio

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

!!! note
    Details coming soon!

<h2>High-Throughput Video & Audio Ingestion</h2>

HERMES brings high-bandwidth video and audio data synchronized alongside your other sensors.

<!-- In gait laboratories and clinical assessment corridors, optical validation is essential to verify gait kinematics, ground-truth motor blocks, and participant safety. However, streaming multiple high-speed cameras (e.g., 1080p @ 120 FPS) generates hundreds of megabytes per second. -->

<!-- HERMES couples **direct SDK frame ingestion** into raw byte circular buffers with **asynchronous FFmpeg hardware-accelerated video encoding**. -->

<!-- ---

## Basler Industrial Cameras

The `pysio-hermes-basler` package interfaces industrial USB3 and GigE machine-vision cameras via the Basler pylon SDK.

* **Package**: `pysio-hermes-basler`
* **Transport**: USB 3.0 or Gigabit Ethernet (GigE Vision).
* **Frame Rates**: 60 FPS to 240+ FPS.
* **Synchronization**: Hardware trigger input (TTL pulse) or software timestamp synchronization via HERMES `toa_s`.
* **Zero-Copy Memory**: Incoming image buffers are written directly into flat byte ring buffers (`RawBytesSharedMemoryCircularBuffer`), paired with index pointers recording frame ID, byte offset, and Unix epoch arrival time.


### Hardware Codec Acceleration (FFmpeg)

Encoding raw video in software can consume 100% of CPU cores, robbing computational headroom from real-time AI and control loops.

HERMES provides pre-configured hardware-accelerated codec profiles that offload video compression directly to GPU hardware encoders:

| Hardware Platform | Codec Configuration Template | Hardware Engine |
| :--- | :--- | :--- |
| **NVIDIA GPU (GeForce / RTX)** | `examples/video_codec_nvidia.yml` | NVENC (`h264_nvenc`, `hevc_nvenc`) |
| **Intel CPU / Arc GPU** | `examples/video_codec_intel.yml` | QuickSync (`h264_qsv`) |
| **AMD CPU / Radeon GPU** | `examples/video_codec_amd.yml` | AMF (`h264_amf`) |
| **NVIDIA Jetson (Orin / Xavier)**| `examples/video_codec_jetson.yml`| V4L2 Hardware Codec (`h264_v4l2m2m`) |

#### Example Codec Configuration:

```yaml
# video_codec_nvidia.yml
video_codec:
  encoder: "h264_nvenc"
  preset: "p4"          # Fast real-time profile
  pixel_format: "yuv420p"
  bitrate: "8M"
  gop_size: 30
  extra_args:
    - "-rc"
    - "cbr"
    - "-zerolatency"
    - "1"
```

---

## Acoustic Devices

Capturing acoustic feedback, clinician vocal cues, or environmental sounds:
* **Package**: `pysio-hermes-mic`
* **Transport**: PortAudio / ALSA device streaming.
* **Sampling Rate**: 16 kHz to 48 kHz (16-bit PCM).
* **Persistence**: Encoded asynchronously to MP3 or lossless FLAC streams. -->
