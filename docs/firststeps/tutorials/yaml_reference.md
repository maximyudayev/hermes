---
hide:
  - tags
tags:
  - clinical
  - engineering
---

# YAML Configuration Reference

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

## The HERMES Experiment Schema

Every experiment in HERMES is driven by a single YAML configuration file. This document provides a complete, annotated reference template explaining each parameter.

!!! tip "For Clinicians: Zero-Code Configuration"
    If you prefer not to write or edit YAML files manually, the **HERMES Visual Node Diagramming Tool** generates and validates this exact configuration structure automatically through a drag-and-drop interface.

---

## Complete Annotated Template

=== "📄 Annotated YAML Configuration"
    ```yaml
    # =========================================================================
    # EXPERIMENT METADATA & GLOBAL PERSISTENCE SETTINGS
    # =========================================================================
    experiment:
      # Human-readable identifier used for folder creation and log tagging
      name: "parkinson_gait_study_patient_04"

      # Storage flush interval in seconds.
      # Data accumulated in RAM shared memory is committed to disk every N seconds.
      # Recommendation: 2.0 to 5.0 seconds.
      flush_period_s: 3.0

      # Destination directory where HDF5 (.h5) and video (.mkv) files will be saved.
      output_dir: "./data/trial_sessions"

      # Optional execution duration in seconds. If omitted, runs until user stops.
      duration_s: 300

    # =========================================================================
    # DISTRIBUTED HOST TOPOLOGY
    # =========================================================================
    hosts:
      # -----------------------------------------------------------------------
      # Host 1: Master Station (Orchestrator, Storage, and Optical Cameras)
      # -----------------------------------------------------------------------
      master_workstation:
        # IP address of the local network interface
        ip: "192.168.0.110"

        # Exactly ONE host must be declared as is_master: true
        is_master: true

        # List of software nodes running locally on this machine
        nodes:
          # Optical High-Speed Camera Producer
          - name: "camera_frontal"
            type: "hermes.basler.BaslerProducer"
            camera_serial: "22849102"
            frame_rate: 120
            pixel_format: "bayer_rggb8"
            buf_len: 600  # Holds 5 seconds of video frames in index ring

          # Storage Process (Handles HDF5 and MKV writing)
          - name: "disk_storage"
            type: "hermes.base.storage.Storage"
            # mode: 'stream' writes periodically to disk. 'dump' keeps in RAM until end.
            mode: "stream"

      # -----------------------------------------------------------------------
      # Host 2: Wearable Companion Computer (Patient Backpack)
      # -----------------------------------------------------------------------
      wearable_companion:
        # Network IP of the wearable companion computer
        ip: "192.168.0.102"
        is_master: false

        # SSH credentials for auto-spawning remote processes
        user: "pi"
        ssh_port: 22

        # Optional: Explicit path to hermes-cli executable on the remote host
        remote_hermes_bin: "/home/pi/.venv/bin/hermes-cli"

        nodes:
          # Wireless IMU Ingestion Node
          - name: "shank_imus"
            type: "hermes.dots.DotsProducer"
            sampling_rate_hz: 100
            buf_len: 1500
            devices:
              - mac: "D4:22:CD:00:1A:2B"
                bundle_name: "imu_left"
              - mac: "D4:22:CD:00:3C:4D"
                bundle_name: "imu_right"

          # Closed-Loop Edge AI Gait Detector
          - name: "gait_phase_detector"
            type: "hermes.torch.TorchPipeline"
            model_path: "/home/pi/models/gait_classifier_quantized.pt"
            window_size: 50
    ```

=== "🎨 Visual Designer Mapping"
    In the **HERMES Visual Node Designer**, the parameters above correspond directly to visual block inspector fields:
    * `experiment.flush_period_s` $\rightarrow$ Project Settings $\rightarrow$ **Flush Cadence Slider**.
    * `hosts.master_workstation` $\rightarrow$ Canvas **Host Container Block**.
    * `nodes.camera_frontal` $\rightarrow$ Drag-and-drop **Basler Camera Node**.
    * `nodes.gait_phase_detector` $\rightarrow$ Drag-and-drop **PyTorch AI Node**.
