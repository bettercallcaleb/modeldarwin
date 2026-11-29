# ModelDarwin

**Four Cameras. One Persistent World.**

ModelDarwin explores persistent, low-resolution 3D road-world reconstruction from surround RGB cameras and calibrated poses.

## Research preview v0.1 — World Explorer

This first open-source release contains the portable CPU renderer, snapshot format, interactive local browser viewer, and four reconstructed synthetic world snapshots. It does **not** yet contain the perception pipeline, model weights, or training data. Explore reconstructed 3D state rather than replay a video.

![World Explorer](docs/viewer-desktop.png)

## Quick start

Tested with Python 3.13.5 on Ubuntu. Clone this repository, then:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
NUMBA_NUM_THREADS=4 python viewer.py
```

Open http://127.0.0.1:8765. Choose a snapshot and change orbit, elevation, and distance. The first render may take several seconds for compilation. No GPU, PyTorch, model weights or external service is required.

To render a single image:

```bash
python snapshot.py snapshots/world-794-239.npz --azimuth 90 --out view.png
```

Run regression tests: `python -m unittest discover -s tests`.

## Architecture under research

Four RGB cameras + known poses → perception → persistent road / vertical voxel / TSDF / paint / actor state → independent renderer.

This release implements the last stage and provides saved state from the preceding research pipeline. Snapshots contain no source or target RGB frames. Unknown space is not filled with invented geometry.

## Evidence

Four snapshots, 177–279 KiB each, from two synthetic road layouts. The CPU renderer matched the originating runtime exactly across 36 tested views (RGB, depth, semantic labels and paint masks). Local warmed HTTP rendering averaged 33 ms on the development machine. These measure rendering fidelity and local performance, not real-road accuracy or deployment guarantees. See [validation](docs/validation.json) and [scope and provenance](docs/PROVENANCE.md).

## Research methods and results

- [Technical roadmap and implementation recipe](docs/TECHNICAL_ROADMAP.md): selected architecture, camera geometry, training budgets, fusion rules and validation protocol.
- [Experiment registry](docs/EXPERIMENT_REGISTRY.md): positive results, rejected approaches, privileged controls and measured tradeoffs.

## Roadmap

- Package perception and checkpoint dependencies with reproducible commands.
- Verify redistribution rights for training inputs and model weights before release.
- Explore a static-site browser renderer.
- Evaluate fresh scenes and real-world inputs separately.

No affiliation with Tesla. This is an experimental visualization project, not an autonomous driving or safety system.

Code and included generated snapshots and preview images: Apache-2.0. Third-party dependencies retain their own licenses.
