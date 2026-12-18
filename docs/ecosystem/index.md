---
hide:
  - tags
tags:
  - clinical
  - engineering
---

# Sensor & AI Ecosystem Hub

<div style="margin-bottom: 1.5rem;">
  <span class="role-pill role-pill-clinical">Clinical Track</span>
  <span class="role-pill role-pill-engineering">Engineering Track</span>
</div>

## Modular, Separately Installable Subpackages

HERMES is designed with a **thin, high-performance core** (`pysio-hermes`) and a rich ecosystem of specialized hardware and AI subpackages. This modular architecture ensures that you only install the dependencies and OEM software required for your specific experimental setup.

``` mermaid
flowchart TD
    Core["<strong>pysio-hermes</strong><br/>(Core)"]
    
    Bio["Biomechanics\n& MoCap"]
    Phys["Physiology\n& Bio-Signals"]
    AI["Vision, Audio\n& Edge AI"]

    Core --> Bio
    Core --> Phys
    Core --> AI
```

---

## Ecosystem Directory & Status

<svg style="display: none;" aria-hidden="true">
<defs>
<symbol id="icon-linux" viewBox="0 0 448 512">
<path fill="currentColor" d="M220.9 123.3c1 .5 1.8 1.7 3 1.7 1.1 0 2.8-.4 2.9-1.5.2-1.4-1.9-2.3-3.2-2.9-1.7-.7-3.9-1-5.5-.1-.4.2-.8.7-.6 1.1.3 1.3 2.3 1.1 3.4 1.7M199 125c1.2 0 2-1.2 3-1.7 1.1-.6 3.1-.4 3.5-1.6.2-.4-.2-.9-.6-1.1-1.6-.9-3.8-.6-5.5.1-1.3.6-3.4 1.5-3.2 2.9.1 1 1.8 1.5 2.8 1.4m221 278.8c-3.6-4-5.3-11.6-7.2-19.7-1.8-8.1-3.9-16.8-10.5-22.4-1.3-1.1-2.6-2.1-4-2.9-1.3-.8-2.7-1.5-4.1-2 9.2-27.3 5.6-54.5-3.7-79.1-11.4-30.1-31.3-56.4-46.5-74.4-17.1-21.5-33.7-41.9-33.4-72C311.1 85.4 315.7.1 234.8 0 132.4-.2 158 103.4 156.9 135.2c-1.7 23.4-6.4 41.8-22.5 64.7-18.9 22.5-45.5 58.8-58.1 96.7-6 17.9-8.8 36.1-6.2 53.3-6.5 5.8-11.4 14.7-16.6 20.2-4.2 4.3-10.3 5.9-17 8.3s-14 6-18.5 14.5c-2.1 3.9-2.8 8.1-2.8 12.4 0 3.9.6 7.9 1.2 11.8 1.2 8.1 2.5 15.7.8 20.8-5.2 14.4-5.9 24.4-2.2 31.7 3.8 7.3 11.4 10.5 20.1 12.3 17.3 3.6 40.8 2.7 59.3 12.5 19.8 10.4 39.9 14.1 55.9 10.4 11.6-2.6 21.1-9.6 25.9-20.2 12.5-.1 26.3-5.4 48.3-6.6 14.9-1.2 33.6 5.3 55.1 4.1.6 2.3 1.4 4.6 2.5 6.7v.1c8.3 16.7 23.8 24.3 40.3 23 16.6-1.3 34.1-11 48.3-27.9 13.6-16.4 36-23.2 50.9-32.2 7.4-4.5 13.4-10.1 13.9-18.3.4-8.2-4.4-17.3-15.5-29.7M223.8 87.3c9.8-22.2 34.2-21.8 44-.4 6.5 14.2 3.6 30.9-4.3 40.4-1.6-.8-5.9-2.6-12.6-4.9 1.1-1.2 3.1-2.7 3.9-4.6 4.8-11.8-.2-27-9.1-27.3-7.3-.5-13.9 10.8-11.8 23-4.1-2-9.4-3.5-13-4.4-1-6.9-.3-14.6 2.9-21.8m-40.7-11.5c10.1 0 20.8 14.2 19.1 33.5-3.5 1-7.1 2.5-10.2 4.6 1.2-8.9-3.3-20.1-9.6-19.6-8.4.7-9.8 21.2-1.8 28.1 1 .8 1.9-.2-5.9 5.5-15.6-14.6-10.5-52.1 8.4-52.1m-13.6 60.7c6.2-4.6 13.6-10 14.1-10.5 4.7-4.4 13.5-14.2 27.9-14.2 7.1 0 15.6 2.3 25.9 8.9 6.3 4.1 11.3 4.4 22.6 9.3 8.4 3.5 13.7 9.7 10.5 18.2-2.6 7.1-11 14.4-22.7 18.1-11.1 3.6-19.8 16-38.2 14.9-3.9-.2-7-1-9.6-2.1-8-3.5-12.2-10.4-20-15-8.6-4.8-13.2-10.4-14.7-15.3q-2.1-7.35 4.2-12.3m3.3 334c-2.7 35.1-43.9 34.4-75.3 18-29.9-15.8-68.6-6.5-76.5-21.9-2.4-4.7-2.4-12.7 2.6-26.4v-.2c2.4-7.6.6-16-.6-23.9-1.2-7.8-1.8-15 .9-20 3.5-6.7 8.5-9.1 14.8-11.3 10.3-3.7 11.8-3.4 19.6-9.9 5.5-5.7 9.5-12.9 14.3-18 5.1-5.5 10-8.1 17.7-6.9 8.1 1.2 15.1 6.8 21.9 16l19.6 35.6c9.5 19.9 43.1 48.4 41 68.9m-1.4-25.9c-4.1-6.6-9.6-13.6-14.4-19.6 7.1 0 14.2-2.2 16.7-8.9 2.3-6.2 0-14.9-7.4-24.9-13.5-18.2-38.3-32.5-38.3-32.5-13.5-8.4-21.1-18.7-24.6-29.9s-3-23.3-.3-35.2c5.2-22.9 18.6-45.2 27.2-59.2 2.3-1.7.8 3.2-8.7 20.8-8.5 16.1-24.4 53.3-2.6 82.4.6-20.7 5.5-41.8 13.8-61.5 12-27.4 37.3-74.9 39.3-112.7 1.1.8 4.6 3.2 6.2 4.1 4.6 2.7 8.1 6.7 12.6 10.3 12.4 10 28.5 9.2 42.4 1.2 6.2-3.5 11.2-7.5 15.9-9 9.9-3.1 17.8-8.6 22.3-15 7.7 30.4 25.7 74.3 37.2 95.7 6.1 11.4 18.3 35.5 23.6 64.6 3.3-.1 7 .4 10.9 1.4 13.8-35.7-11.7-74.2-23.3-84.9-4.7-4.6-4.9-6.6-2.6-6.5 12.6 11.2 29.2 33.7 35.2 59 2.8 11.6 3.3 23.7.4 35.7 16.4 6.8 35.9 17.9 30.7 34.8-2.2-.1-3.2 0-4.2 0 3.2-10.1-3.9-17.6-22.8-26.1-19.6-8.6-36-8.6-38.3 12.5-12.1 4.2-18.3 14.7-21.4 27.3-2.8 11.2-3.6 24.7-4.4 39.9-.5 7.7-3.6 18-6.8 29-32.1 22.9-76.7 32.9-114.3 7.2m257.4-11.5c-.9 16.8-41.2 19.9-63.2 46.5-13.2 15.7-29.4 24.4-43.6 25.5s-26.5-4.8-33.7-19.3c-4.7-11.1-2.4-23.1 1.1-36.3 3.7-14.2 9.2-28.8 9.9-40.6.8-15.2 1.7-28.5 4.2-38.7 2.6-10.3 6.6-17.2 13.7-21.1.3-.2.7-.3 1-.5.8 13.2 7.3 26.6 18.8 29.5 12.6 3.3 30.7-7.5 38.4-16.3 9-.3 15.7-.9 22.6 5.1 9.9 8.5 7.1 30.3 17.1 41.6 10.6 11.6 14 19.5 13.7 24.6M173.4 148.7c2 1.9 4.7 4.5 8 7.1 6.6 5.2 15.8 10.6 27.3 10.6 11.6 0 22.5-5.9 31.8-10.8 4.9-2.6 10.9-7 14.8-10.4s5.9-6.3 3.1-6.6-2.6 2.6-6 5.1c-4.4 3.2-9.7 7.4-13.9 9.8-7.4 4.2-19.5 10.2-29.9 10.2s-18.7-4.8-24.9-9.7c-3.1-2.5-5.7-5-7.7-6.9-1.5-1.4-1.9-4.6-4.3-4.9-1.4-.1-1.8 3.7 1.7 6.5"/>
</symbol>
<symbol id="icon-windows" viewBox="0 0 448 512">
<path fill="currentColor" d="m0 93.7 183.6-25.3v177.4H0zm0 324.6 183.6 25.3V268.4H0zm203.8 28L448 480V268.4H203.8zm0-380.6v180.1H448V32z"/>
</symbol>
<symbol id="icon-apple" viewBox="0 0 384 512">
<path fill="currentColor" d="M319.1 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7-55.8.9-115.1 44.5-115.1 133.2 0 26.2 4.8 53.3 14.4 81.2 12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9m-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3"/>
</symbol>
<symbol id="icon-raspberry" viewBox="0 0 24 24">
<path fill="currentColor" d="m19.896 10.896-.173-.303c.007-2.174-1.002-3.06-2.179-3.734.356-.094.724-.172.825-.619.611-.156.74-.44.8-.74.16-.106.696-.406.64-.92.3-.207.467-.473.382-.85.322-.35.407-.641.27-.909.387-.48.215-.73.05-.982.29-.525.034-1.088-.776-.994-.322-.473-1.024-.366-1.133-.364-.121-.152-.281-.282-.775-.219-.32-.285-.677-.236-1.046-.096-.438-.34-.727-.068-1.058.036-.53-.171-.652.063-.912.158-.578-.12-.754.141-1.03.418l-.323-.006c-.872.506-1.305 1.536-1.459 2.066-.153-.53-.586-1.56-1.457-2.066l-.323.006C9.942.501 9.766.239 9.19.36 8.927.265 8.806.03 8.276.202 8.059.134 7.86-.007 7.624 0a.7.7 0 0 0-.405.166c-.37-.14-.727-.189-1.046.096-.494-.063-.654.068-.776.22-.108-.003-.81-.11-1.133.363-.81-.094-1.065.47-.776.994-.165.252-.336.502.05.982-.136.268-.051.558.27.91-.084.376.083.642.383.849-.056.515.48.814.639.92.061.3.19.584.801.74.1.448.469.525.825.619-1.177.673-2.186 1.56-2.18 3.735l-.172.302c-1.349.809-2.562 3.406-.664 5.517.124.661.332 1.136.517 1.661.277 2.117 2.084 3.108 2.56 3.226.699.524 1.443 1.02 2.45 1.37.948.963 1.976 1.33 3.01 1.33h.046c1.034 0 2.062-.367 3.01-1.33 1.007-.35 1.751-.847 2.45-1.37.476-.118 2.284-1.109 2.56-3.226.186-.525.394-1 .517-1.66 1.899-2.112.685-4.71-.664-5.518m-1.04-.371c-.07.876-4.635-3.05-3.846-3.181 2.139-.356 3.919.896 3.847 3.18m-2.015 4.365c-1.148.74-2.802.262-3.695-1.069s-.686-3.01.462-3.75 2.803-.263 3.696 1.068c.892 1.33.686 3.01-.463 3.75M13.66 1.372c.04.197.084.321.135.358.254-.272.462-.55.788-.813.001.154-.077.321.117.443a2.3 2.3 0 0 1 .727-.624c-.152.26-.026.34.055.448.24-.206.468-.414.91-.576-.12.148-.29.292-.11.461.247-.154.496-.309 1.083-.418-.132.147-.406.295-.24.442Q17.59.915 18.158.84c-.182.15-.334.296-.184.412.332-.102.79-.24 1.237-.121l-.283.285c-.032.038.662.03 1.12.036-.167.232-.338.456-.437.855.045.046.272.02.486 0-.22.462-.6.578-.69.776.135.101.32.075.524.006-.158.325-.49.548-.751.812.066.047.182.075.456.043a4.2 4.2 0 0 1-.88.703c.06.07.272.068.467.072-.313.307-.717.466-1.095.667.188.13.323.1.467.097-.267.22-.722.335-1.144.467.08.125.16.159.332.194-.447.247-1.087.134-1.268.26.044.125.167.206.314.274-.72.041-2.688-.027-3.065-1.516.737-.81 2.081-1.76 4.394-2.934-1.8.602-3.423 1.405-4.782 2.51-1.598-.744-.496-2.62.283-3.365m-1.613 5.372c1.133-.012 2.536.832 2.53 1.629-.005.702-.985 1.271-2.52 1.26-1.505-.017-2.518-.715-2.514-1.395.002-.56 1.228-1.527 2.504-1.494m-5.764-.6c.172-.036.252-.07.332-.195-.422-.132-.877-.247-1.145-.466.145.001.28.031.468-.097-.378-.201-.782-.36-1.095-.667.195-.005.406-.002.467-.073a4.2 4.2 0 0 1-.88-.703c.274.032.39.004.456-.043-.262-.264-.593-.487-.751-.812.203.069.389.095.523-.006-.089-.198-.47-.314-.69-.776.215.02.442.046.487 0-.1-.399-.27-.623-.437-.855.458-.007 1.152.002 1.12-.036l-.283-.285c.447-.119.905.019 1.237.121.15-.116-.002-.263-.184-.412q.569.076 1.034.254C7.106.946 6.833.798 6.7.651c.587.11.836.264 1.083.418.18-.17.01-.313-.111-.46.443.161.67.37.911.575.081-.108.207-.187.055-.448.315.178.552.389.727.624.194-.122.116-.289.117-.442.326.261.534.54.788.812.05-.037.095-.161.135-.358.78.745 1.88 2.621.283 3.365C9.33 3.633 7.707 2.83 5.909 2.228c2.312 1.174 3.656 2.124 4.392 2.933-.377 1.49-2.345 1.558-3.065 1.516.147-.068.27-.149.314-.273-.18-.126-.821-.013-1.268-.26m2.817 1.133c.788.13-3.777 4.056-3.847 3.18C5.18 8.174 6.96 6.922 9.1 7.278m-4.847 8.756c-1.109-.879-1.466-3.453.59-4.61 1.24-.327.419 5.052-.59 4.61m4.266 4.6c-.626.371-2.145.218-3.225-1.31-.729-1.282-.635-2.587-.123-2.97.765-.46 1.946.16 2.856 1.2.792.94 1.153 2.592.492 3.08m-1.242-5.61c-1.148-.74-1.355-2.42-.462-3.75s2.547-1.81 3.695-1.068c1.148.74 1.355 2.42.463 3.75-.893 1.331-2.547 1.81-3.695 1.069m4.795 8.229c-1.376.058-2.726-1.11-2.708-1.516-.02-.594 1.676-1.058 2.782-1.03 1.113-.049 2.607.352 2.61.884.018.517-1.355 1.684-2.684 1.662m2.759-5.858c.008 1.39-1.226 2.522-2.757 2.53-1.53.007-2.777-1.114-2.785-2.504v-.026c-.008-1.39 1.226-2.523 2.756-2.53s2.778 1.113 2.786 2.503zm3.855 2.003c-1.186 1.62-2.792 1.684-3.39 1.232-.625-.58-.148-2.385.71-3.374.98-1.092 2.03-1.804 2.76-1.248.492.483.78 2.301-.08 3.39m1.072-3.43c-1.009.44-1.83-4.938-.59-4.61 2.057 1.157 1.7 3.73.59 4.61m-.026-8.328h.299v-.53h.299c.15 0 .205.062.226.205.015.108.011.239.048.325h.298c-.053-.076-.052-.236-.057-.321-.01-.138-.051-.28-.198-.318v-.004c.15-.06.215-.18.215-.34 0-.206-.154-.375-.397-.375h-.732zm.299-1.126h.327c.133 0 .205.058.205.188 0 .137-.072.194-.205.194h-.327zm-1.034.464a1.27 1.27 0 1 0 2.54 0 1.27 1.27 0 0 0-2.54 0m2.328 0a1.058 1.058 0 1 1-2.116 0 1.058 1.058 0 0 1 2.116 0"/>
</symbol>
<symbol id="icon-nvidia" viewBox="0 0 24 24">
<path fill="currentColor" d="M8.948 8.798v-1.43a7 7 0 0 1 .424-.018c3.922-.124 6.493 3.374 6.493 3.374s-2.774 3.851-5.75 3.851a3.7 3.7 0 0 1-1.158-.185v-4.346c1.528.185 1.837.857 2.747 2.385l2.04-1.714s-1.492-1.952-4-1.952a6 6 0 0 0-.796.035m0-4.735v2.138l.424-.027c5.45-.185 9.01 4.47 9.01 4.47s-4.08 4.964-8.33 4.964a6.5 6.5 0 0 1-1.095-.097v1.325c.3.035.61.062.91.062 3.957 0 6.82-2.023 9.593-4.408.459.371 2.34 1.263 2.73 1.652-2.633 2.208-8.772 3.984-12.253 3.984-.335 0-.653-.018-.971-.053v1.864H24V4.063zm0 10.326v1.131c-3.657-.654-4.673-4.46-4.673-4.46s1.758-1.944 4.673-2.262v1.237H8.94c-1.528-.186-2.73 1.245-2.73 1.245s.68 2.412 2.739 3.11M2.456 10.9s2.164-3.197 6.5-3.533V6.201C4.153 6.59 0 10.653 0 10.653s2.35 6.802 8.948 7.42v-1.237c-4.84-.6-6.492-5.936-6.492-5.936"/>
</symbol>
</defs>
</svg>

<div class="hermes-grid">

  <div class="hermes-card">
    <h3>👁️ Eye-Tracking: Pupil Labs Core</h3>
    <p>
      <code>pysio-hermes-pupillabs</code><br>
      Direct dual 400 Hz eye cameras and 60 Hz world-view scene camera low-latency streaming and real-time eye tracking.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="Not tested: Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge" title="Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge" title="NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#pupil-labs">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🔥 Edge AI: PyTorch Wrapper</h3>
    <p>
      <code>pysio-hermes-torch</code><br>
      Wrapper for native PyTorch deep learning models. Ingests zero-copy shared memory data and emits real-time predictions.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge" title="Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge" title="NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="ai_torch/">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>📹 External Cameras: Basler</h3>
    <p>
      <code>pysio-hermes-basler</code><br>
      High-resolution Basler GigE cameras capturing 30+ Hz synchronized multi-view video directly into memory.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge platform-badge--wip" title="Not tested: Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="video_audio/#basler-cameras">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>📹 Web Cameras: Integrated / USB</h3>
    <p>
      <code>pysio-hermes-webcam</code><br>
      Low-latency live video streaming of integrated and attached USB cameras directly into memory.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge platform-badge--wip" title="WIP: Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>WIP</strong></span>
      <a href="video_audio/#webcam">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🎙️ PC Microphones: Integrated / USB</h3>
    <p>
      <code>pysio-hermes-mic</code><br>
      Low-latency live audio streaming of integrated and attached USB microphones directly into memory.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="Not tested: Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="Not tested: NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="video_audio/#mic">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>⚡ Electromyography: Delsys sEMG</h3>
    <p>
      <code>pysio-hermes-delsys</code><br>
      Direct streaming from Delsys Trigno USB base station of 16 channel wireless surface electromyography (sEMG) sensors at up to 4,370 Hz.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge platform-badge--wip" title="WIP: Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>WIP</strong></span>
      <a href="physiological/#delsys-semg">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>⚡ Electromyography: Cometa sEMG</h3>
    <p>
      <code>pysio-hermes-cometa</code><br>
      Direct streaming from Cometa WavePlus USB base station of 8-16 channel wireless surface electromyography (sEMG) sensors at up to 2,000 Hz.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge platform-badge--wip" title="Not tested: Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#cometa-semg">View Docs →</a>
    </div>
  </div>
  
  <div class="hermes-card">
    <h3>🧠 Electrophysiology: TMSi SAGA</h3>
    <p>
      <code>pysio-hermes-tmsi</code><br>
      Clinical-grade electrophysiological EEG/ECG/EOG/HD-EMG data streaming from TMSi SAGA system at up to 4,000 Hz.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#tmsi-saga">View Docs →</a>
    </div>
  </div>
  
  <div class="hermes-card">
    <h3>💪 Muscle Oxygenation: Moxy</h3>
    <p>
      <code>pysio-hermes-moxy</code><br>
      Portable non-invasive NIRS device for real-time muscle oxygenation (SmO2) and total hemoglobin (tHb) data streaming through ANT+ wireless protocol.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge platform-badge--wip" title="Not tested: Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="Not tested: Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="Not tested: Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="Not tested: NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#moxy">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🕺 Full-Body MoCap: Xsens MVN</h3>
    <p>
      <code>pysio-hermes-mvn</code><br>
      Integration with Xsens MVN Analyze MoCap suits. Streams 23-segment 3D-pose, joint angles, linear and angular segment kinematics, subject Center of Mass, and 17-tracker raw IMU and orientation data.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux (Network Stream Receiver)"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11 (MVN Host)"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Apple macOS (Network Stream Receiver)"><svg><use href="#icon-apple"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="mocap_sensors/#xsens-mvn">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🕺 Biomechanics: Vicon Nexus</h3>
    <p>
      <code>pysio-hermes-vicon</code><br>
      Bridge to DataStream SDK for real-time marker-based MoCap, ground reaction plates, and electrophysiology data (e.g. Delsys/Cometa) from the Vicon system.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Beta</strong></span>
      <a href="physiological/#vicon-nexus">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🏃 Kinematics: Nicla Sense ME</h3>
    <p>
      <code>pysio-hermes-niclasenseme</code><br>
      Open-source Bluetooth Low Energy (BLE) multi-sensor ingestion of Arduino Nicla Sense ME IMUs with inertial, orientation and ambient data.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge" title="Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge" title="NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="mocap_sensors/#xsens-niclasenseme">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🏃 Kinematics: Movella DOTs</h3>
    <p>
      <code>pysio-hermes-dots</code><br>
      Synchronized Bluetooth Low Energy (BLE) multi-sensor ingestion of Movella DOT wearable IMUs with inertial and orientation data.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge platform-badge--wip" title="WIP: Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge platform-badge--wip" title="WIP: NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="mocap_sensors/#movella-dots">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🏃 Kinematics: Xsens Awinda MTw</h3>
    <p>
      <code>pysio-hermes-awinda</code><br>
      Synchronized 802.15.4 multi-sensor ingestion of Xsens Awinda MTw IMUs with inertial and orientation data, through the Xsens portable USB receiver.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="mocap_sensors/#xsens-awinda">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>👣 Plantar Pressure: Moticon Insoles</h3>
    <p>
      <code>pysio-hermes-moticon</code><br>
      Bridge to OpenGo Desktop for real-time plantar pressure distribution, Center of Pressure (COP) coordinates, and total force streaming from Moticon OpenGo wireless sensor insoles.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="physiological/#moticon-opengo">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>📊 Data Annotation: PysioViz GUI</h3>
    <p>
      <code>pysioviz</code><br>
      Complementary editable PyQt6 desktop dashboard for multi-modal timeline visualization, gait event labeling, ground truth generation, and AI overlays plotting.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Apple macOS"><svg><use href="#icon-apple"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="pysioviz/">View Docs →</a>
    </div>
  </div>

  <div class="hermes-card">
    <h3>🛠️ Your Custom Devices</h3>
    <p>
      <code>pysio-hermes-&lt;yours&gt;</code><br>
      Subpackage templates to integrate new commercial sensors or your own custom hardware devices and algorithms.
    </p>
    <div class="hermes-card-platforms">
      <span class="platform-badge" title="Linux"><svg><use href="#icon-linux"/></svg></span>
      <span class="platform-badge" title="Windows 10 / 11"><svg><use href="#icon-windows"/></svg></span>
      <span class="platform-badge" title="Apple macOS"><svg><use href="#icon-apple"/></svg></span>
      <span class="platform-badge" title="Raspberry Pi (ARM64)"><svg><use href="#icon-raspberry"/></svg></span>
      <span class="platform-badge" title="NVIDIA Jetson (CUDA)"><svg><use href="#icon-nvidia"/></svg></span>
    </div>
    <div class="hermes-card-footer">
      <span>Status: <strong>Production</strong></span>
      <a href="custom_extensions/">View Docs →</a>
    </div>
  </div>
</div>

---

<!-- ## Future Satellite Documentation Sites

Each subpackage is maintained in its own dedicated repository. Under the upcoming multi-repo documentation architecture (`mkdocs-multirepo`), each package's complete API and hardware setup guides will be unified directly into this mono-hub. -->
