# Motion Capture & Biomechanics Plugins

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-engineering">Hardware Ecosystem</span>
  <span class="role-pill role-pill-clinical">Biomechanics</span>
</div>

## Integrated Biomechanical & Inertial Sensors

HERMES provides plug-and-play streaming integrations for the industry-standard motion capture and inertial measurement systems.

---

## 1. Movella (Xsens) DOTs (`pysio-hermes-dots`)

Movella DOTs are ultra-lightweight, wireless inertial measurement units designed for human movement tracking.

* **Package**: `pysio-hermes-dots`
* **Transport**: Bluetooth Low Energy (BLE 5.0) via native OS Bluetooth stack or USB BLE dongles.
* **Sampling Rate**: Up to 120 Hz per sensor.
* **Telemetry Channels**: 3D Acceleration ($m/s^2$), 3D Angular Velocity ($rad/s$), and 4D Orientation Quaternions.

```yaml
# Ingestion block inside experiment.yml
- name: "shank_imus"
  type: "hermes.dots.DotsProducer"
  sampling_rate_hz: 100
  devices:
    - mac: "D4:22:CD:00:1A:2B"
      bundle_name: "imu_left_shank"
    - mac: "D4:22:CD:00:3C:4D"
      bundle_name: "imu_right_shank"
```

---

## 2. Xsens MVN Analyze MoCap Suit (`pysio-hermes-mvn`)

The Xsens MVN suit is a gold-standard full-body kinematic tracking system utilizing 17 body-worn inertial sensors.

* **Package**: `pysio-hermes-mvn`
* **Transport**: UDP broadcast or ZeroMQ stream directly from MVN Analyze software.
* **Sampling Rate**: Up to 240 Hz.
* **Telemetry Channels**: 23 joint segment positions ($x,y,z$), orientations (quaternions), segment velocities, and 3D Center of Mass (CoM).
* **OEM Requirement**: Requires an active license of Xsens MVN Analyze with Network Streamer enabled.

---

## 3. Xsens Awinda (`pysio-hermes-awinda`)

Xsens Awinda utilizes a dedicated wireless station for synchronized multi-IMU capture with hardware-timed synchronization triggers.

* **Package**: `pysio-hermes-awinda`
* **Transport**: USB master base station.
* **Sampling Rate**: Up to 100 Hz synchronized across up to 17 sensors.
* **Key Feature**: Zero wireless packet drop over proprietary RF protocols, ideal for high-impact athletic and gait biomechanics.

---

## 4. Vicon Nexus Integration (`pysio-hermes-vicon`)

For optical motion capture labs using retroreflective markers and infrared cameras:

* **Package**: `pysio-hermes-vicon`
* **Transport**: Vicon DataStream SDK over Gigabit Ethernet.
* **Sampling Rate**: 100 Hz to 500 Hz.
* **Telemetry Channels**: 3D labeled marker coordinates, reconstructed kinematic skeleton models, and synchronized analog force plate channels.
