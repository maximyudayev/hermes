---
hide:
  - tags
tags:
  - clinical
---

# Experiment Builder: Visual Node Diagramming

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-deployments">Tooling</span>
</div>

!!! note
    Details coming soon!

<h2>Zero-Code Experiment Design for Clinicians</h2>

While engineers often prefer editing text-based YAML configuration files, clinical trial leads require a clear, visual overview of the experimental topology without the risk of syntax errors or broken indentation.

To bridge this gap, HERMES features **Experiment Builder** an integrated visual node diagramming canvas that allows clinicians and researchers to configure multi-device experiments visually.

<div class="hermes-placeholder">
  <div class="placeholder-icon">🎨</div>
  <div class="placeholder-title">Demo + Link Coming Soon!</div>
  <div class="placeholder-desc">
    Interactive node-graph interface showing sensor blocks connected to Master and Slave broker nodes with click-to-configure property inspectors.
  </div>
</div>
<div class="figure-caption">The Experiment Builder allows researchers to construct complex sensing topologies through simple drag-and-drop actions.</div>

---

## How It Works

Under the hood, Experiment Builder performs real-time validation against the HERMES configurations capability of each selected sensor, and adjusts to be usable with `hermes-cli`:

```mermaid
flowchart LR
    A["Clinician Drags\nSensor & AI Blocks"] --> B["Canvas Validates Connections\n(Sampling rates, IP addresses, Topics)"]
    B --> C["Export Configuration\nFiles for Your Trials"]
```

<!-- ### Key Capabilities

1. **Host & Device Assignment**: Drag a "Host Computer" block onto the canvas, specify its network IP address (e.g., `192.168.0.102` for an onboard exoskeleton PC), and drag sensors into its container.
2. **Channel & Rate Validation**: The designer automatically enforces valid hardware sampling rates (e.g., preventing a user from setting an IMU to an unsupported frequency) and verifies that shared memory buffer sizes comply with the recommended flush period.
3. **Topic Mapping**: Visual wires connect Producer outputs to AI Pipeline inputs or Storage nodes, eliminating manual string-matching errors for ZeroMQ topics.
4. **One-Click Export**: Save configurations directly as `.yml` files ready for command-line execution or press **Run Session** to launch the experiment directly from the interface.

---

## Example: Visual vs. Generated YAML

When a clinician creates a 2-host experiment on the canvas connecting an sEMG system and an IMU to a master recording console, the visual designer automatically generates the underlying configuration:

=== "🎨 Visual Designer View"
    ```
    +------------------------------------------------------------------+
    | [Master Host: 192.168.0.110]                                     |
    |   +---------------------+    +------------------------------+    |
    |   | Cometa WavePlus     | -> | Storage (HDF5 + MKV)         |    |
    |   | (sEMG @ 2000 Hz)    |    | (Flush Period: 5.0 s)        |    |
    |   +---------------------+    +------------------------------+    |
    +------------------------------------------------------------------+
               |
               | (Distributed ZeroMQ Link)
               v
    +------------------------------------------------------------------+
    | [Slave Host: 192.168.0.105 (Exoskeleton Controller)]             |
    |   +---------------------+    +------------------------------+    |
    |   | Movella DOTs IMU    | -> | AI Gait Phase Pipeline       |    |
    |   | (Kinematics @ 100Hz)|    | (PyTorch Closed-Loop Model)  |    |
    |   +---------------------+    +------------------------------+    |
    +------------------------------------------------------------------+
    ```

=== "📄 Generated YAML Equivalent"
    ```yaml
    experiment:
      name: "gait_rehabilitation_trial"
      flush_period_s: 5.0
      output_dir: "./data/trial_01"

    hosts:
      master:
        ip: "192.168.0.110"
        is_master: true
        nodes:
          - name: "emg_collector"
            type: "hermes.cometa.CometaProducer"
            sampling_rate_hz: 2000
            channels: ["TA_L", "SOL_L", "GAS_L", "RF_L"]
      
      slave_exo:
        ip: "192.168.0.105"
        user: "robot"
        is_master: false
        nodes:
          - name: "shank_imu"
            type: "hermes.dots.DotsProducer"
            sampling_rate_hz: 100
    ``` -->

---

## Benefits for Clinical Research Teams

* **Prevents Protocol Deviation**: Research assistants cannot accidentally run invalid configurations or enter mismatched channel names.
* **Rapid Reconfiguration**: Changing from a 4-sensor gait protocol to an 8-sensor fatigue protocol takes seconds - simply toggle sensor blocks on the canvas.
* **Immediate Visual Feedback**: Device status indicators turn green as each physical sensor connects, confirming full system health before the patient stands up.
