# Tutorials

This section provides hands-on tutorials to help you understand how to implement, configure, and expand the HERMES framework.

We cover the entire closed-loop research workflow:

```mermaid
flowchart LR
    A[Data Acquisition] --> B[Closed-loop AI worker] --> C[Data Annotation & Training]
    C --> A
```

---

## Available Tutorials

### 1. [Data Acquisition](acquisition.md)
Learn how to create a simple sensor network configuration using the built-in `DummyProducer` node. This tutorial covers:
*   Writing a single-host configuration.
*   Understanding the output file structure.
*   Checking the contents of hierarchical HDF5 files.

### 2. [Closed-loop AI Worker](ai-worker.md)
Build a real-time predictive pipeline using the `Pipeline` class. This tutorial walks you through:
*   Subscribing to incoming sensor data bundles.
*   Integrating a machine learning model (e.g., PyTorch) for real-time inference.
*   Broadcasting results back to the broker to command interventions.
*   Comparing synchronous (reactive) vs. asynchronous (parallel) data generation.

### 3. [Data Annotation](annotation.md)
Discover how to analyze and label your captured datasets using **PysioViz**, our visualization dashboard. This tutorial covers:
*   Visualizing synchronized physiological signals alongside videos.
*   Annotating segments of data to create ground-truth labels.
*   Exporting labeled data for subsequent model training.
