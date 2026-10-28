# Nodes Package Overview

The `hermes.base.nodes` package provides the framework-level implementation of execution workers. Every data capture, AI inference, or actuation task in HERMES is wrapped inside a `Node` executing in its own dedicated process.

All Nodes inherit a common Finite State Machine (FSM) to coordinate synchronized initialization, streaming, and graceful shutdown.

---

## Node Hierarchy

*   **[Node Interface](node.md#hermes.base.nodes.node_interface)**: Defines the core abstract hooks required by the FSM execution engine.
*   **[Node](node.md#hermes.base.nodes.node)**: The base abstract class. It initializes ZeroMQ control sockets, registers state triggers, and starts the state machine loop when called.
*   **[Node States](node.md#hermes.base.nodes.node_states)**: Concrete FSM state classes representing `StartState`, `SubscribeState`, `SyncState`, `RunningState`, `KillState`, and `JoinState`.
*   **[Producer Node](producer.md)**: Abstract base node designed to interface with hardware sensors. It captures data bundles, pushes them to local shared memory, and broadcasts them via an XPUB socket.
*   **[Consumer Node](consumer.md)**: Base node designed to receive streamed data bundles from the broker via a SUB socket and feed them into a local pipeline, database, or device.
*   **[Pipeline Node](pipeline.md)**: A dual-mode node combining Consumer and Producer properties. It subscribes to input sensor streams, processes them (e.g., executing AI model inference), and publishes predictions. It supports reactive (synchronous) or parallel (asynchronous) processing modes.
