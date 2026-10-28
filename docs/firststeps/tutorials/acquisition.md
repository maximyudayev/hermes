# Tutorial: Data Acquisition

In this tutorial, we will configure a single-host system, spin up a simulated data producer, capture its stream in real time, and inspect the resulting HDF5 files.

---

## 1. The Configuration Setup

We will use the provided config file `examples/dummy.yml`. This file configures a local broker on localhost (`127.0.0.1`) that manages a single `DummyProducer` node.

Here is the configuration details:

```yaml
host_ip: "127.0.0.1"
is_master_broker: True

# No distributed connections needed for local testing
remote_subscriber_ips: []
remote_publisher_ips: []
connections: []

logging_spec:
  stream_period_s: 10
  is_quiet: True
  stream_hdf5: True    # Stream directly into HDF5
  dump_csv: False

# Specify our DummyProducer node
producer_specs:
  - package: "dummy"
    class: "DummyProducer"
    node_id: "dummy_producer"
    settings:
      sampling_rate_hz: 100    # Generate 100 samples/sec
      payload_num_bytes: 100   # Size of each sample array
      buf_len: 10000           # Circular buffer capacity
```

---

## 2. Running the Experiment

We will execute the CLI command from the root folder of HERMES. We will set the output directory to `C:\Users\maxim\Documents\Code\Frameworks\hermes\core\data` and tell the broker to stop automatically after **10 seconds** using the `-d` argument:

```bash
hermes-cli -o .\data -f examples/dummy.yml -d 10 -e subject=01 session=test
```

### What happens behind the scenes:
1.  The Master Broker starts up.
2.  The Broker launches the `DummyProducer` node in a separate child process.
3.  The Producer launches a background `Storage` process.
4.  The nodes synchronize with the local broker using router/dealer sockets.
5.  At the synchronised start time, the broker sends `CMD_GO`.
6.  The `DummyProducer` captures data at 100 Hz, pushes it to its local shared memory buffer, and publishes to the broker.
7.  The `Storage` process pulls from shared memory periodically and flushes the samples to disk.
8.  After 10 seconds, the Master Broker shuts down the execution loop, triggers graceful teardown, and exits.

---

## 3. Examining Output Directory

After completion, HERMES creates the following file structure inside the output directory:

```
C:\Users\maxim\Documents\Code\Frameworks\hermes\core\data\
└───subject_01_session_test/
    ├───127.0.0.1.log
    └───subject_01_session_test_dummy_producer.hdf5
```

*   `127.0.0.1.log`: Text file containing system logs from the host device broker and nodes.
*   `subject_01_session_test_dummy_producer.hdf5`: Hierarchical HDF5 file containing the numerical data streams.

---

## 4. Reading HDF5 Data in Python

HERMES structures files by grouping datasets inside the HDF5 file using data bundles and channels.

You can inspect the contents using the `h5py` Python library:

```python
import h5py
import numpy as np
import matplotlib.pyplot as plt

filepath = r"data/subject_01_session_test/subject_01_session_test_dummy_producer.hdf5"

with h5py.File(filepath, "r") as f:
    # 1. Print available groups (corresponds to data bundles)
    print("Bundles inside file:", list(f.keys()))
    
    # 2. Get reference to our dummy sensor bundle
    # Note: DummyProducer uses 'sensor_emulator1' & 'sensor_emulator2' bundles
    bundle = f["sensor_emulator1"]
    print("Channels inside emulator bundle:", list(bundle.keys()))
    
    # 3. Read timestamps and data arrays
    # - 'toa_s': float64 Time of Arrival on host
    # - 'data': the payload array
    timestamps = np.array(bundle["toa_s"])
    data_payload = np.array(bundle["data"])

    # 4. Print shapes
    print("Timestamps shape:", timestamps.shape)
    print("Data payload shape:", data_payload.shape)

    # 5. Plot the signals to verify continuity
    plt.figure(figsize=(10, 4))
    plt.plot(timestamps - timestamps[0], data_payload[:, 0], label="Channel 0")
    plt.xlabel("Time since start (seconds)")
    plt.ylabel("Value")
    plt.title("Captured Realtime Stream")
    plt.legend()
    plt.show()
```