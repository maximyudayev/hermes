# PyTorch Edge AI Integration

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Ecosystem Plugin</span>
  <span class="role-pill role-pill-safety">Sub-20ms Inference</span>
</div>

## `pysio-hermes-torch`: Drop-In Streaming PyTorch Inference

The `pysio-hermes-torch` package bridges PyTorch deep learning models directly into HERMES real-time closed-loop pipelines with **zero memory serialization overhead**.

```
[ Incoming Bio-Signals (sEMG / IMU) ]
                  │
                  ▼ (Direct Pointer Slice)
[ Shared Memory Circular Buffer ]
                  │
                  ▼ (Zero-Copy NumPy View: [Batch, Channels, WindowLen])
[ PyTorch TorchPipeline Worker Process ]
                  │
                  ▼ (GPU / CPU Tensor Forward Pass)
[ Real-Time Predictions & Actuator Commands ]
```

---

## Installation & Prerequisites

```bash
pip install pysio-hermes-torch
```

Ensure you have installed a PyTorch build matching your edge hardware (CUDA for NVIDIA Jetson/workstations, or CPU/OpenVINO/ROCm):

```bash
# Example for PyTorch with CUDA support
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

---

## Architecture: The `TorchPipeline` Archetype

A HERMES `Pipeline` both **consumes** incoming sensor telemetry from shared memory and **produces** processed control/prediction streams.

```python
from hermes_torch.pipeline import TorchPipeline
import torch

class GaitPhaseEstimator(TorchPipeline):
    def init_model(self):
        """Loads and optimizes the PyTorch model onto the target device."""
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = torch.jit.load(self.config["model_path"], map_location=self.device)
        self.model.eval()

    def process_data(self, inputs: dict):
        """
        Executes real-time inference on the latest window of shared memory data.
        inputs contains zero-copy numpy views into the sensor bundles.
        """
        # 1. Zero-copy extract latest 50 samples of shank acceleration & sEMG
        imu_view = inputs["imu_shank"]["accel_xyz"][-50:]  # Shape: [50, 3]
        emg_view = inputs["emg_leg"]["filtered_semg"][-50:] # Shape: [50, 8]

        # 2. Convert to PyTorch Tensor with zero copies
        x = torch.from_numpy(imu_view).float().unsqueeze(0).to(self.device)

        # 3. Fast Forward Pass (< 5 ms)
        with torch.no_grad():
            gait_phase_logits = self.model(x)
            phase_id = torch.argmax(gait_phase_logits, dim=-1).item()

        # 4. Emit prediction to actuator node or visualization topic
        self.publish(
            topic="intervention.gait_phase",
            data={"phase_id": phase_id, "confidence": float(torch.max(gait_phase_logits))}
        )
```

---

## Real-Time Optimization Best Practices

1. **TorchScript / JIT Compilation**: Always export your models using `torch.jit.trace` or `torch.jit.script` to eliminate Python runtime overhead.
2. **CUDA Graphs**: For fixed-size input tensors, capture your forward pass in a CUDA graph to reduce GPU launch latency from 1.5 ms down to under $50\,\mu\text{s}$.
3. **Quantization (INT8)**: On resource-constrained wearable companions (e.g., Raspberry Pi 5 or LattePanda), quantize weights to INT8 to run inference in under $8\,\text{ms}$ on CPU.
