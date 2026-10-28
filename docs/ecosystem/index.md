# Sensor & AI Ecosystem Hub

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Ecosystem Directory</span>
  <span class="role-pill role-pill-engineering">Modular Architecture</span>
</div>

## Modular, Separately Installable Subpackages

HERMES is designed with a **thin, high-performance core** (`pysio-hermes`) and a rich ecosystem of specialized hardware and AI subpackages. This modular architecture ensures that you only install the dependencies and OEM software required for your specific experimental setup.

```
                    ┌───────────────────────────┐
                    │  pysio-hermes (Core SDK)  │
                    └─────────────┬─────────────┘
                                  │
         ┌────────────────────────┼────────────────────────┐
         ▼                        ▼                        ▼
┌──────────────────┐    ┌───────────────────┐    ┌──────────────────┐
│  Biomechanics &  │    │  Physiology &     │    │  Vision, Audio & │
│  MoCap Plugins   │    │  Bio-Signals      │    │  Edge AI Models  │
└──────────────────┘    └───────────────────┘    └──────────────────┘
```

---

## Ecosystem Directory & Status

<div class="hermes-grid">
  <div class="hermes-card">
    <h3>🔥 Edge AI: PyTorch Wrapper</h3>
    <p>
      <code>pysio-hermes-torch</code><br>
      High-performance wrapper for PyTorch deep learning models. Ingests zero-copy shared memory sliding windows and emits real-time inference predictions.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="ai_torch/">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>⚡ Electrophysiology: Cometa sEMG</h3>
    <p>
      <code>pysio-hermes-cometa</code><br>
      Direct streaming from Cometa WavePlus wireless surface electromyography (sEMG) systems at up to 2,000 Hz per channel.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#cometa-semg">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🏃 Inertial MoCap: Movella DOTs</h3>
    <p>
      <code>pysio-hermes-dots</code><br>
      Bluetooth Low Energy (BLE) multi-sensor ingestion for Movella (Xsens) DOT wearable IMUs with synchronized 3D quaternion output.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="mocap_sensors/#movella-dots">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🕺 Full-Body MoCap: Xsens MVN</h3>
    <p>
      <code>pysio-hermes-mvn</code><br>
      Integration with Xsens MVN Analyze MoCap suits. Streams 23-segment joint kinematics, segment positions, and global Center of Mass.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="mocap_sensors/#xsens-mvn">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>👣 Plantar Pressure: Moticon Insoles</h3>
    <p>
      <code>pysio-hermes-moticon</code><br>
      Plantar pressure distribution, Center of Pressure (COP) coordinates, and ground reaction forces from Moticon OpenGo wireless sensor insoles.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#moticon-opengo">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🧠 Multi-Channel Bio: TMSi SAGA</h3>
    <p>
      <code>pysio-hermes-tmsi</code><br>
      Clinical-grade electrophysiological data acquisition for TMSi SAGA EEG/HD-sEMG systems at up to 4,000 Hz.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#tmsi-saga">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>👁️ Eye-Tracking: Pupil Labs Core</h3>
    <p>
      <code>pysio-hermes-pupillabs</code><br>
      Dual 200 Hz eye cameras and world-view scene camera streaming with real-time pupil dilation and 2D/3D gaze point estimation.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#pupil-labs">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>📹 Industrial Cameras: Basler</h3>
    <p>
      <code>pysio-hermes-basler</code><br>
      High-speed machine vision streaming via Basler pylon SDK. Captures up to 120 FPS synchronized video directly into raw byte ring buffers.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="video_audio/#basler-cameras">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>📊 Data Annotation: PysioViz GUI</h3>
    <p>
      <code>pysioviz</code><br>
      Complementary PyQt6 desktop dashboard for multi-modal timeline visualization, gait event labeling, and ground truth generation.
    </p>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="pysioviz/">View Docs →</a>
    </div>
  </div>
</div>

---

## Future Satellite Documentation Sites

Each subpackage is maintained in its own dedicated repository. Under the upcoming multi-repo documentation architecture (`mkdocs-multirepo`), each package's complete API and hardware setup guides will be unified directly into this mono-hub.

* [hermes-torch Repository](https://github.com/maximyudayev/hermes-torch)
* [hermes-dots Repository](https://github.com/maximyudayev/hermes-dots)
* [hermes-mvn Repository](https://github.com/maximyudayev/hermes-mvn)
* [hermes-cometa Repository](https://github.com/maximyudayev/hermes-cometa)
* [hermes-moticon Repository](https://github.com/maximyudayev/hermes-moticon)
* [hermes-basler Repository](https://github.com/maximyudayev/hermes-basler)
* [pysioviz Repository](https://github.com/maximyudayev/pysioviz)
