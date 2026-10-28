# Tutorial: Closed-loop AI Worker

This tutorial explains how to deploy real-time Edge AI models using the HERMES framework. We will walk through creating a custom `Pipeline` node that consumes raw sensor signals, runs machine learning inference, and publishes real-time prediction results back to the system.

<div align="center">
  <img src="../../assets/images/closed_loop.png" alt="HERMES Closed-loop AI Processing Flow" width="80%" />
  <br>
  <em>Figure 2: Closed-loop data flow: Sensors -> Producer -> Broker -> Pipeline (AI model) -> Consumer (Intervention Device).</em>
</div>

---

## 1. Reactive vs. Asynchronous Pipelines

When subclassing `Pipeline`, you have two modes of data processing and generation:

### Reactive (Synchronous) Mode
*   **How it works**: Every time a packet arrives on subscribed inputs, the `_process_data(topic, msg)` method is triggered. Within this method, you process the incoming data and immediately call `self._publish(...)`.
*   **Best for**: Fast, low-overhead algorithms (e.g., threshold detection, bandpass filtering, simple linear regression) where processing time is much smaller than the sampling interval.

### Parallel (Asynchronous) Mode
*   **How it works**: Configured by setting `is_async_generate: true`. Sockets continue receiving sensor packets and writing them into local `DataContainer` buffers in the background. In parallel, the ZeroMQ poller triggers `_generate_data()` at a rate defined by the output sampling rate to query buffers, execute inference, and publish predictions.
*   **Best for**: Deep learning models (e.g., CNNs, LSTMs) that run on sliding windows of historical data, or where inference takes a variable amount of time. This mode ensures that a slow inference step does not block the receipt of incoming sensor samples.

---

## 2. Implementing a Custom Pipeline Node

Below is a complete template for a custom Pipeline Node. This node consumes an IMU sensor stream, extracts a sliding window, runs an inference function, and outputs a classification prediction.

```python
import numpy as np
from typing import Optional
from hermes.base.nodes.pipeline import Pipeline
from hermes.utils.types import LoggingSpec, NewData

class IntentPredictionPipeline(Pipeline):
    """A HERMES pipeline that consumes raw IMU stream and predicts user intent."""

    def __init__(
        self,
        node_id: str,
        host_ip: str,
        data_out_spec: dict,
        data_in_specs: list[dict],
        logging_spec: LoggingSpec,
        is_async_generate: Optional[bool] = True,
        **kwargs
    ) -> None:
        super().__init__(
            node_id=node_id,
            host_ip=host_ip,
            data_out_spec=data_out_spec,
            data_in_specs=data_in_specs,
            logging_spec=logging_spec,
            is_async_generate=is_async_generate,
            **kwargs
        )
        # Initialize your ML Model here
        self.model = None
        self.window_size = 100
        print(f"[{self.node_id}] Initialized Predictor Node", flush=True)

    def _connect(self) -> bool:
        """Connect to underlying hardware or initialize models. Return True if successful."""
        # Load weights or establish connection
        self.model = self._load_my_pytorch_model()
        return True

    def _keep_samples(self) -> None:
        """Called once synchronization completes. Pre-allocate arrays if needed."""
        pass

    def _process_data(self, topic: str, msg: NewData) -> None:
        """Callback triggered when a new data bundle arrives from subscribed nodes.
        
        The incoming data is automatically pushed to local shared memory circular buffers 
        in `self._data_containers_in`.
        """
        # In Async mode, we just let HERMES cache the incoming data.
        # In Sync (Reactive) mode, you would run model inference and call _publish here.
        pass

    def _generate_data(self) -> None:
        """Triggered periodically (based on output sample rate) in Async mode.
        
        Extracts sliding window from buffers, runs inference, and publishes.
        """
        # 1. Access the raw IMU container
        imu_container = self._data_containers_in["imu_sensor"]
        
        # 2. Safely pop the last N samples (e.g., 100 timesteps) from shared memory
        # We query the 'sensor_emulator1' bundle in the container
        available_samples = imu_container.get_num_samples_available("sensor_emulator1")
        
        if available_samples >= self.window_size:
            # Pop returns a generator over np.ndarray views of the channels
            # We pop the window_size oldest elements
            popped = dict(imu_container.pop(num_oldest_to_pop=self.window_size))
            raw_signal = popped["sensor_emulator1"]["data"] # Shape: [window_size, channels]
            timestamps = popped["sensor_emulator1"]["toa_s"]
            
            # 3. Preprocess and run model inference
            input_tensor = np.expand_dims(raw_signal, axis=0) # Add batch dimension
            prediction_logits = self.model(input_tensor)      # Shape: [1, num_classes]
            predicted_class = np.argmax(prediction_logits, axis=1)[0]
            
            # 4. Publish the prediction to the broker and save locally
            process_time = timestamps[-1] # Align prediction timestamp with last raw sample
            prediction_payload = {
                "intent_prediction": {
                    "toa_s": np.array([process_time]),
                    "label": np.array([predicted_class], dtype=np.int32)
                }
            }
            self._publish(process_time, prediction_payload)

    def _stop_new_data(self) -> None:
        """Cleanup code when the pipeline is stopped."""
        print(f"[{self.node_id}] Stopping inference.", flush=True)

    def _load_my_pytorch_model(self):
        # Placeholder for PyTorch loading code
        # import torch
        # return torch.jit.load("model.pt")
        return lambda x: np.random.randn(1, 3) # Mock model returning random logits for 3 classes
```

---

## 3. Configuration in YAML

To deploy this node, register it in your experiment configuration file. Set the `data_in_specs` to subscribe to your producer node, and configure the `data_out_spec` to preallocate the prediction buffer.

```yaml
# ... broker settings ...

producer_specs:
  - package: "dummy"
    class: "DummyProducer"
    node_id: "imu_sensor"
    settings:
      sampling_rate_hz: 100
      payload_num_bytes: 6
      buf_len: 10000

pipeline_specs:
  - package: "my_custom_package" # Folder where your class resides
    class: "IntentPredictionPipeline"
    node_id: "intent_predictor"
    settings:
      is_async_generate: True
      
      # Declare predictions output layout
      data_out_spec:
        intent_prediction:
          label:
            data_type: "int32"
            sample_size: [1]
            buf_len: 1000
            
      # Declare inputs we subscribe to
      data_in_specs:
        - package: "dummy"
          class: "DummyProducer"
          node_id: "imu_sensor"
          topics: ["sensor_emulator1"] # Subscribed bundle topics
          settings:
            sampling_rate_hz: 100
            payload_num_bytes: 6
            buf_len: 10000
```