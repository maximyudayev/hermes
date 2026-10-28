---
hide:
  - navigation
  - toc
  - footer
---

<div align="center">
  <img src="assets/logo_light.png" alt="HERMES Logo" width="400" id="logo-light" />
  <img src="assets/logo_dark.png" alt="HERMES Logo" width="400" id="logo-dark" />
  
  <h3><strong>H</strong>eterogeneous <strong>E</strong>dge <strong>R</strong>ealtime <strong>M</strong>easurement and <strong>E</strong>xecution <strong>S</strong>ystem</h3>
  
  <p><em>A Unified Open-Source Framework for Realtime Multimodal Physiological Sensing, Edge AI, and Intervention in Closed-Loop Smart Healthcare Applications</em></p>
</div>

<hr />

## Overview

**HERMES** (named after the Greek god of communication and speed) is a high-performance Python-based middleware framework designed to coordinate distributed, multi-sensor systems. It enables synchronized, real-time data acquisition, edge AI inference, and closed-loop feedback or intervention for smart healthcare, medical-tech, and human-in-the-loop applications.

By utilizing a multiprocessing, zero-copy architecture and a hierarchical network synchronization scheme, HERMES achieves:
*   **Sub-millisecond data alignment** across heterogeneous wired/wireless devices (e.g., IMUs, EEG, EMG, Pupil Labs smartglasses, cameras).
*   **Zero-copy local data sharing** via shared memory circular buffers, maximizing throughput and minimizing processing latency.
*   **Edge AI integration**, allowing PyTorch and other deep learning models to be easily wrapped in closed-loop pipelines.
*   **Robust multi-host synchronization**, automatically managing connections and starting distributed experiments simultaneously across the local network.

<div align="center">
  <img src="assets/images/overview.png" alt="HERMES Distributed Host Architecture" width="80%" />
  <br>
  <em>Figure 1: High-level overview of the HERMES distributed architecture and data flow on a single host.</em>
</div>

---

## Core Features

=== "Data Acquisition"
    Simultaneously ingest data from multiple commercial and custom sensors.
    
    *   **Validated Integrations**: Out-of-the-box support for Pupil Labs, Basler cameras, Movella DOTs, Xsens MoCap, Cometa sEMG, Moticon pressure insoles, and TMSi physiological signals.
    *   **Custom Extensibility**: Easy-to-use namespace templates to integrate new sensors in minutes.

=== "Edge AI Processing"
    Run low-latency, real-time inference at the edge.
    
    *   **Reactive & Async Pipes**: Process incoming data synchronously as it arrives, or generate feedback asynchronously.
    *   **PyTorch Wrapper**: Built-in support to run deep learning model inference in closed loops.

=== "Synchronized Logging"
    Continuous recording with zero-copy buffer sharing.
    
    *   **Hierarchical HDF5**: Clean structured format for multi-channel numerical sensor data.
    *   **FFmpeg Integration**: Stream and encode high-resolution video/audio to MKV/MP4 and MP3 files asynchronously.

=== "Distributed Spawning"
    Orchestrate multi-device experiments from a single master console.
    
    *   **SSH Orchestration**: Master automatically connects, configures, and launches slave nodes over the local network.
    *   **Barrier Synchronization**: FSM-based Broker coordination ensures all devices begin capturing and processing synchronously.

---

## Where to Go Next?

*   **[Getting Started](firststeps/index.md)**: Install the core framework, set up NTP synchronization, and run your first experiment.
*   **[Architecture Details](architecture/index.md)**: Read how HERMES is designed from the ground up for low-latency zero-copy streaming.
*   **[Tutorials](firststeps/tutorials/index.md)**: Explore hands-on guides for capturing data, creating an AI worker, and annotating datasets.
*   **[API Reference](api/index.md)**: Deep dive into the classes, methods, and utilities.

---

## Citation

If you use HERMES in your research or product, please cite our preprint:

```bibtex
@preprint{yudayev2026hermes,
   title={HERMES: A Unified Open-Source Framework for Realtime Multimodal Physiological Sensing, Edge AI, and Intervention in Closed-Loop Smart Healthcare Applications}, 
   author={Yudayev, Maxim and Carlon, Juha and Lamsal, Diwas and Stefanova, Vayalet and Filtjens, Benjamin},
   year={2026},
   eprint={2601.12610},
   archivePrefix={arXiv},
   primaryClass={eess.SY},
   doi={10.48550/arXiv.2601.12610}, 
}
```
