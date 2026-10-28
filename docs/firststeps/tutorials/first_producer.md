# Building a Custom Sensor Node: The 6-Step Recipe

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Developer Guide</span>
  <span class="role-pill role-pill-safety">Deterministic Recipe</span>
</div>

## Extending HERMES to New Hardware

One of the core strengths of HERMES is its modularity. Integrating a custom physical sensor, an analog data acquisition board, or an embedded motor controller follows a strict, deterministic **6-step recipe**.

```mermaid
flowchart LR
    S1["1. DataContainer\nDeclare Shared Channels"] --> S2["2. Hardware Handler\nIsolated OS Polling Process"]
    S2 --> S3["3. Node Class\nZeroMQ Messaging & FSM"]
    S3 --> S4["4. Topic Map\nExpose Stream Topics"]
    S4 --> S5["5. YAML Config\nDefine Rates & Buffers"]
    S5 --> S6["6. Verification\nDry-Run Benchmark Test"]
```

---

## Step 1: Define the `DataContainer`

The `DataContainer` allocates and manages pre-dimensioned shared memory ring buffers. It guarantees zero-copy local IPC and automatic synchronized HDF5 logging.

Create `my_sensor/container.py`:

```python
from hermes.base.data_container import DataContainer

class MySensorDataContainer(DataContainer):
    def __init__(self, config: dict):
        super().__init__(config)

        # Register channel bundle: "imu_shank"
        # CRITICAL RULE: Every bundle MUST include a 'toa_s' timestamp channel!
        self.add_channel(
            channel_name="toa_s",
            bundle_name="imu_shank",
            sample_size=[1],
            dtype="float64",
            sampling_rate_hz=config.get("sampling_rate_hz", 100.0),
            buf_len=config.get("buf_len", 1500)
        )

        self.add_channel(
            channel_name="accel_xyz",
            bundle_name="imu_shank",
            sample_size=[3],
            dtype="float64",
            sampling_rate_hz=config.get("sampling_rate_hz", 100.0),
            buf_len=config.get("buf_len", 1500)
        )

        self.add_channel(
            channel_name="gyro_xyz",
            bundle_name="imu_shank",
            sample_size=[3],
            dtype="float64",
            sampling_rate_hz=config.get("sampling_rate_hz", 100.0),
            buf_len=config.get("buf_len", 1500)
        )
```

---

## Step 2: Implement the Hardware `Handler` Process

!!! danger "Never Run Blocking Hardware I/O in the Node Process"
    Serial, BLE, CAN, or vendor SDK polling must run in an isolated background process (`launch_handler`) to prevent stalling the ZeroMQ messaging engine.

Create `my_sensor/handler.py`:

```python
import time
from multiprocessing import Event
from hermes.utils.time_utils import get_time

def run_my_sensor_handler(
    config: dict,
    container: MySensorDataContainer,
    is_ready_event: Event,
    is_cleanup_event: Event
):
    """Isolated hardware communication loop running in its own OS process."""
    # 1. Initialize hardware connection (Serial / BLE / CAN)
    port = config.get("port", "/dev/ttyUSB0")
    baudrate = config.get("baudrate", 115200)
    print(f"[Handler] Initializing physical sensor on {port}...")
    time.sleep(0.5)  # Simulate vendor SDK handshake

    # 2. Signal readiness to the parent Node
    is_ready_event.set()
    print("[Handler] Sensor ready. Entering streaming loop.")

    sampling_period = 1.0 / config.get("sampling_rate_hz", 100.0)

    try:
        while not is_cleanup_event.is_set():
            t_start = time.perf_counter()

            # 3. Read raw physical sensor packet
            # In real implementations, replace this with vendor SDK calls:
            # raw_bytes = serial_conn.read(packet_size)
            toa_now = get_time()  # High-precision Unix epoch seconds
            accel_data = [0.02, -0.98, 0.15]  # [3] float64
            gyro_data = [0.001, -0.002, 0.05] # [3] float64

            # 4. Write directly into shared memory with zero copies
            container.put(
                bundle_name="imu_shank",
                data={
                    "toa_s": [toa_now],
                    "accel_xyz": accel_data,
                    "gyro_xyz": gyro_data
                }
            )

            # 5. Maintain deterministic cycle timing
            elapsed = time.perf_counter() - t_start
            sleep_time = sampling_period - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    finally:
        print("[Handler] Closing physical hardware connection...")
```

---

## Step 3: Implement the `Node` Class

The Node manages network registration, ZeroMQ polling, synchronization barriers, and topic routing.

Create `my_sensor/node.py`:

```python
from hermes.base.nodes.producer import Producer
from hermes.utils.mp_utils import launch_handler
from .container import MySensorDataContainer
from .handler import run_my_sensor_handler

class MySensorProducer(Producer):
    def __init__(self, config: dict):
        super().__init__(config)
        self.container = MySensorDataContainer(config)

    def launch_handler_process(self):
        """Spawns the isolated hardware handler process."""
        self.handler_process = launch_handler(
            target=run_my_sensor_handler,
            args=(self.config, self.container, self.is_ready_event, self.is_cleanup_event)
        )
```

---

## Step 4: Register the Topic Map

The topic map defines which data streams can be subscribed to by other nodes over the ZeroMQ network.

```python
    def register_topic_map(self):
        """Maps user-friendly network topics to internal shared memory bundles."""
        return {
            "telemetry.all": ["imu_shank"],
            "telemetry.kinematics": ["imu_shank"]
        }
```

---

## Step 5: Declare the YAML Configuration

Declare your new node inside your experiment configuration:

```yaml
experiment:
  name: "custom_sensor_verification"
  flush_period_s: 5.0
  output_dir: "./data/test_01"

hosts:
  localhost:
    ip: "localhost"
    is_master: true
    nodes:
      - name: "shank_imu"
        type: "my_sensor.node.MySensorProducer"
        port: "/dev/ttyUSB0"
        sampling_rate_hz: 100
        buf_len: 1500

      - name: "storage"
        type: "hermes.base.storage.Storage"
        mode: "stream"
```

---

## Step 6: Verify and Benchmark

Execute a 10-second dry run to verify zero-copy throughput and zero dropped samples:

```bash
hermes-cli run experiment.yml --duration 10
```

Verify that the output directory contains `sensor_data.h5` and that your channels (`accel_xyz`, `gyro_xyz`, and `toa_s`) contain exactly 1,000 samples.
