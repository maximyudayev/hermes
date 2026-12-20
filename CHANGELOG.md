# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!-- insertion marker -->
## [v0.6.1](https://github.com/maximyudayev/hermes/releases/tag/v0.6.1) - 2026-12-20

<small>[Compare with 0.6.0](https://github.com/maximyudayev/hermes/compare/0.6.0...v0.6.1)</small>

### Features

- Structured JSON run logs for debugging ([6bf5414](https://github.com/maximyudayev/hermes/commit/6bf541411fb6f83a3cb591fc348cd5f85f7fee2b) by Maxim Yudayev).
- Print session summary on exit ([e24251a](https://github.com/maximyudayev/hermes/commit/e24251a926378c99f3ccfeb43ac6983abc387620) by Maxim Yudayev).
- Continuous optionally sessions saved as swappable rotated files for easier data management ([48247d3](https://github.com/maximyudayev/hermes/commit/48247d3d4cb43222ce173676ed6860c2dc027bb9) by Maxim Yudayev).

### Bug Fixes

- Missing remote broker sync states ([0995df5](https://github.com/maximyudayev/hermes/commit/0995df5d595f73869a56dc95d14c333706319e1f) by Maxim Yudayev).
- Stale `init_time` import ([0a70f5d](https://github.com/maximyudayev/hermes/commit/0a70f5d1e2272d287951f41427d09ecd4b77ea8b) by Maxim Yudayev).

### Performance Improvements

- Improved SW timestamping across platforms ([0848e21](https://github.com/maximyudayev/hermes/commit/0848e212b1ee3ef89ac2eeef7e104a9fda56d24f) by Maxim Yudayev).


## [0.6.0](https://github.com/maximyudayev/hermes/releases/tag/0.6.0) - 2026-10-11

<small>[Compare with 0.5.1](https://github.com/maximyudayev/hermes/compare/0.5.1...0.6.0)</small>

### Features

- hierarchical bundles subscription ([cfe1e71](https://github.com/maximyudayev/hermes/commit/cfe1e71b2c180fc3aee16edf439be25000ecde37) by Maxim Yudayev).
- data folder overwrite flag ([b81284d](https://github.com/maximyudayev/hermes/commit/b81284dd82ef628de9ae455abd78cad0e98836b7) by Maxim Yudayev).
- selective saving of data bundles ([d16231d](https://github.com/maximyudayev/hermes/commit/d16231d513d99e977bf5c44207608f057abf4ce7) by Maxim Yudayev).

### Bug Fixes

- `babykill` does not stop experiment ([e1f1ecb](https://github.com/maximyudayev/hermes/commit/e1f1ecb366ba89dd4104c3943dd2c077252af748) by Maxim Yudayev).
- end packet deserializaiton race condition ([f5bfb3a](https://github.com/maximyudayev/hermes/commit/f5bfb3a9874ee4f568d7bcd0e081a070c05ca135) by Maxim Yudayev).
- Consumer serdes race condition on exit ([98bd927](https://github.com/maximyudayev/hermes/commit/98bd927bde60a71edd219ea55c16850db829665c) by Maxim Yudayev).
- Consumer nodes don't run on new samples ([d22de90](https://github.com/maximyudayev/hermes/commit/d22de90b52a1498a87306db4659ea7e05a72ba83) by Maxim Yudayev).
- quiet audio storage doesn't exit ([49f077b](https://github.com/maximyudayev/hermes/commit/49f077bd70d2cf136f7d3ec23358d09034dc8d97) by Maxim Yudayev).
- chain of sync and async Pipeline deadlocks ([4e7eb05](https://github.com/maximyudayev/hermes/commit/4e7eb0522a89e3ebcd552ac69efe72872885eecd) by Maxim Yudayev).

### Code Refactoring

- moved FSMs to `python-statemachine` ([269c638](https://github.com/maximyudayev/hermes/commit/269c638ca02027db8b3d55cb380b5a36ff84b936) by Maxim Yudayev).
- prettified formatting ([62e1bbe](https://github.com/maximyudayev/hermes/commit/62e1bbe40f61d138cf6066a745d4480399c50eba) by Maxim Yudayev).


## [0.5.1](https://github.com/maximyudayev/hermes/releases/tag/0.5.1) - 2026-08-25

<small>[Compare with 0.5.0](https://github.com/maximyudayev/hermes/compare/0.5.0...0.5.1)</small>

### Features

- backend captures audio data ([c162703](https://github.com/maximyudayev/hermes/commit/c1627036696bee06d6d7da0ddbc605029a01d5bc) by Maxim Yudayev).

## [0.5.0](https://github.com/maximyudayev/hermes/releases/tag/0.5.0) - 2026-07-12

<small>[Compare with 0.4.3](https://github.com/maximyudayev/hermes/compare/0.4.3...0.5.0)</small>

### Features

- Subscribe to subtopics of a Node ([2e86d0b](https://github.com/maximyudayev/hermes/commit/2e86d0bbb03a3851627733f22c76cc940d126a89) by Maxim Yudayev).
- Execute pre-launch hooks ([ccf7739](https://github.com/maximyudayev/hermes/commit/ccf773931ad08a163004b56af093e85bf366773b) by Maxim Yudayev).

### Bug Fixes

- Quiet FFmpeg deadlocks on exit ([5ea5544](https://github.com/maximyudayev/hermes/commit/5ea554477d21fcd731e9a77920a5a53807e525cd) by Maxim Yudayev).

### Performance Improvements

- Minor delay in Node start time ([80bf0c9](https://github.com/maximyudayev/hermes/commit/80bf0c9ed367059bf2698ce779c25c7c316393fc) by Maxim Yudayev).

## [0.4.3](https://github.com/maximyudayev/hermes/releases/tag/0.4.3) - 2026-07-06

<small>[Compare with 0.4.2](https://github.com/maximyudayev/hermes/compare/0.4.2...0.4.3)</small>

### Bug Fixes

- Incorrectly set video ring buffer type ([96ba5c1](https://github.com/maximyudayev/hermes/commit/96ba5c17a3dcd7b78e7173e59973999b91bba542) by Maxim Yudayev).

### Misc

- Hotfix: `python<3.14` compatibility ([96ba993](https://github.com/maximyudayev/hermes/commit/96ba993657d2754a635e2a1c92419a9d81ca3bac) by Maxim Yudayev).

## [0.4.2](https://github.com/maximyudayev/hermes/releases/tag/0.4.2) - 2026-06-28

<small>[Compare with 0.4.1](https://github.com/maximyudayev/hermes/compare/0.4.1...0.4.2)</small>

### Features

- Atomic access to data bundles ([1d47911](https://github.com/maximyudayev/hermes/commit/1d47911150ab44bd8cfb541f312d4b0252a7d653) by Maxim Yudayev). Relates-to: maximyudayev/hermes#33

### Bug Fixes

- FFmpeg subproc can't write MJPEG ([ba6c706](https://github.com/maximyudayev/hermes/commit/f03536cd7dbce670bed506c54f1f647c9bc95f46) by Maxim Yudayev).

### Misc

- wip: changes for video handling in shared buffers ([c1482c2](https://github.com/maximyudayev/hermes/commit/c1482c2be7aedfc8254072765ef9b1ee238ef4f3) by Maxim Yudayev).
- hotfix: API compatibility `python < 3.14` ([c8da363](https://github.com/maximyudayev/hermes/commit/c8da3639ce6b13d437c418495c2e0505c20cb06f) by Maxim Yudayev).

## [0.4.1](https://github.com/maximyudayev/hermes/releases/tag/0.4.1) - 2026-06-19

<small>[Compare with 0.4.0](https://github.com/maximyudayev/hermes/compare/0.4.0...0.4.1)</small>

### Bug Fixes

- Can't broadcast at ring buffer wrap around ([96e0b14](https://github.com/maximyudayev/hermes/commit/96e0b14cd2651c24066a0eba2200e589273a39d0) by Maxim Yudayev).

## [0.4.0](https://github.com/maximyudayev/hermes/releases/tag/0.4.0) - 2026-06-16

<small>[Compare with 0.3.0](https://github.com/maximyudayev/hermes/compare/0.3.0..0.4.0)</small>

### Features

- subproc `Storage` with shared mem `Stream`s ([ecedcb5](https://github.com/maximyudayev/hermes/commit/ecedcb521b2013e5710acdb1c299180ad9366700) by Maxim Yudayev). Resolves: maximyudayev/hermes#33

### Bug Fixes

- Pipelines send extra separator, crashing exit ([a36e895](https://github.com/maximyudayev/hermes/commit/a36e895fc716c5bf2c1e8a674ecdac6be129d3c4) by Maxim Yudayev).

## [0.3.0](https://github.com/maximyudayev/hermes/releases/tag/0.3.0) - 2026-05-05

<small>[Compare with 0.2.0](https://github.com/maximyudayev/hermes/compare/0.2.0..0.3.0)</small>

### Features
- Provides `logging_spec` in config YAML files individually for each `Node` to avoid writing same videos twice (e.g. in smartglasses node, and in AI node that processes the video) ([9bdc286](https://github.com/maximyudayev/hermes/commit/9bdc286593640c52a84ce7caf32e4bdac8fe7507) by Maxim Yudayev).
- Adds configurable PUB/SUB topics for Nodes to allow multiple instances of the same `Node` and avoid clashes at the PUB/SUB layer ([bbe2040](https://github.com/maximyudayev/hermes/commit/bbe20407989c16e231b64305b90ae7ce0368ca9c) by Maxim Yudayev).

### Bug Fixes
- Cross-coupled hosts with `Pipeline` nodes that consume each other's data rebroadcast the same data back and forth, scramble data in HDF5, and lock-up experiment termination ([22c6383](https://github.com/maximyudayev/hermes/commit/22c63830f2615b369d47d4c59e1c2f81ccf6e631) by Maxim Yudayev).

## [0.2.0](https://github.com/maximyudayev/hermes/releases/tag/0.2.0) - 2026-01-18

<small>[Compare with 0.1.8](https://github.com/maximyudayev/hermes/compare/0.1.8..0.2.0)</small>

### Features
- Centralized cross-platform auto-launching of HERMES across multiple remote host sensing devices in separate console windows ([27e3eec](https://github.com/maximyudayev/hermes/commit/27e3eecbdedcc3db1678dd9f2d322381112b3a00), [2af9e19](https://github.com/maximyudayev/hermes/commit/2af9e1978ea77891337a8cf9842d29fcb3f894ef) by Maxim Yudayev).

### Bug Fixes
- STDIN keyboard input fan-out thread doesn't terminate on program completion ([ba811e4](https://github.com/maximyudayev/hermes/commit/ba811e406e01af43ab527203d50472eb656c6852) by Maxim Yudayev).

## [0.1.8](https://github.com/maximyudayev/hermes/releases/tag/0.1.8) - 2025-12-31

<small>[Compare with 0.1.7](https://github.com/maximyudayev/hermes/compare/0.1.7..0.1.8)</small>

### Features

- `Pipeline` split into synchronous processing of incoming data and asynchronous generation of internal outgoing data ([d4c71f4](https://github.com/maximyudayev/hermes/commit/d4c71f49ee36920ef7e0a2ed374a50512e1340fc) by Maxim Yudayev).
- No cluttering periodic terminal input prompts ([53a3c78](https://github.com/maximyudayev/hermes/commit/53a3c78f9a4520849c4e3874f2140454b3b603bc) by Maxim Yudayev).

## [0.1.7](https://github.com/maximyudayev/hermes/releases/tag/0.1.7) - 2025-12-04

<small>[Compare with 0.1.6](https://github.com/maximyudayev/hermes/compare/0.1.6..0.1.7)</small>

### Bug Fixes
- `Broker` doesn't fan-out stdin in multiprocessing -> threading instead.

## [0.1.6](https://github.com/maximyudayev/hermes/releases/tag/0.1.6) - 2025-12-02

<small>[Compare with 0.1.5](https://github.com/maximyudayev/hermes/compare/0.1.5..0.1.6)</small>

### Bug Fixes
- `Broker` and `Storage` use stale clock reference.

## [0.1.5](https://github.com/maximyudayev/hermes/releases/tag/0.1.5) - 2025-12-02

<small>[Compare with 0.1.4](https://github.com/maximyudayev/hermes/compare/0.1.4..0.1.5)</small>

### Code Refactoring
- Replaced `keyboard` package in favor of cancellable daemon thread with `input()` calls, for rootless cross-platform keyboard interaction.

## [0.1.4](https://github.com/maximyudayev/hermes/releases/tag/0.1.4) - 2025-11-28

<small>[Compare with 0.1.3](https://github.com/maximyudayev/hermes/compare/0.1.3..0.1.4)</small>

### Features
- Propagates user keyboard inputs to all threads / `Node`s ([adf9539](https://github.com/maximyudayev/hermes/commit/adf9539796f5155a4435d1fab3bd4dd1e19315fc) by Maxim Yudayev).

## [0.1.3](https://github.com/maximyudayev/hermes/releases/tag/0.1.3) - 2025-11-25

<small>[Compare with 0.1.2](https://github.com/maximyudayev/hermes/compare/0.1.2..0.1.3)</small>

### Features
- Auto convert `video_image_format` YAML configuraiton into FFmpeg codec ([638c045](https://github.com/maximyudayev/hermes/commit/638c04524f5090be45b8af17ee02900d40e3ec86) by Maxim Yudayev).

### Bug Fixes
- Offset in reference time calculations ([8764a36](https://github.com/maximyudayev/hermes/commit/8764a361523dc69a8ad36d8b1809c0c89315a9d1) by Maxim Yudayev).

## [0.1.2](https://github.com/maximyudayev/hermes/releases/tag/0.1.2) - 2025-11-21

<small>[Compare with 0.1.1](https://github.com/maximyudayev/hermes/compare/0.1.1..0.1.2)</small>

### Bug Fixes
- Divergent reference system time across local subprocessed `Node`'s ([83fa178](https://github.com/maximyudayev/hermes/commit/83fa178224bbe06c27242e65c4ff4a90f95b4304) by Maxim Yudayev).

## [0.1.1](https://github.com/maximyudayev/hermes/releases/tag/0.1.1) - 2025-10-19

<small>[Compare with 0.1.0](https://github.com/maximyudayev/hermes/compare/0.1.0..0.1.1)</small>

### Features
- Added `hermes-cli` CLI executable with config-based setup.

### Bug Fixes
- Patched `hermes` modules structure to allow installable namespace packages like `hermes.dots`, `hermes.torch`, etc.

## [0.1.0](https://github.com/maximyudayev/hermes/releases/tag/0.1.0) - 2025-10-11

<small>[Compare with first commit](https://github.com/maximyudayev/hermes/compare/62d012960b15d6571da49b877035506c19446690..0.1.1)</small>

- Initial publically available version of the framework.
