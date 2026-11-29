<h1 align="center">ModelDarwin</h1>
<p align="center"><strong>Four cameras. One persistent world.</strong></p>
<p align="center">From surround RGB to an explorable 3D road world.<br>Not a video. Not a view-locked image. A world you can look at again.</p>
<p align="center">
  <a href="https://github.com/bettercallcaleb/modeldarwin/releases/tag/v0.1.0"><img alt="Research preview v0.1.0" src="https://img.shields.io/badge/Research%20Preview-v0.1.0-3279c8"></a>
  <a href="LICENSE"><img alt="Apache 2.0" src="https://img.shields.io/badge/License-Apache%202.0-777"></a>
  <img alt="CPU viewer" src="https://img.shields.io/badge/Viewer-CPU%20only-238636">
</p>

![One reconstructed world from three viewpoints](docs/world-showcase.png)

<p align="center"><a href="#quick-start">Run the viewer</a> · <a href="docs/TECHNICAL_ROADMAP.md">Build the system</a> · <a href="docs/EXPERIMENT_REGISTRY.md">Explore 77 experiment records</a></p>

## The world is the state. Not the frame.

Most novel-view pipelines ask how to generate the next image. ModelDarwin asks a different question: **what if the system maintains a 3D world, and an image is simply one way to observe it?**

Our research prototype takes four calibrated RGB cameras, reconstructs local road geometry, tracks vehicles and pedestrians, and accumulates observed road markings in a persistent spatial representation. Perception and rendering are separate. You can turn the camera without running the neural networks again.

<p align="center"><img src="docs/world-orbit.gif" width="384" alt="360-degree CPU-rendered orbit of the same reconstructed world snapshot"></p>
<p align="center"><em>Actual 360° render of one saved synthetic world. No video replay, target RGB frames, or generative enhancement.</em></p>

| 77 | 36/36 | 177–279 KiB | ~33 ms |
|:---:|:---:|:---:|:---:|
| Documented experiment records | Exact render comparisons | Saved world snapshots | Mean warm local HTTP render |

The numbers describe the research archive and validated CPU viewer, not real-world reconstruction accuracy or live-driving throughput.

## What you can run today

**Research Preview v0.1 — World Explorer** ships a CPU renderer, a portable NPZ world-state format, four reconstructed snapshots from two synthetic road layouts, and a local interactive browser viewer. Orbit the world, change the elevation, and zoom freely. No GPU, PyTorch, external service, or model weights needed to view the included worlds.

The upstream perception and training pipeline remains a research prototype; its technical methods and results are documented, but its code, weights and capture datasets are not yet packaged for public reproduction.

## Quick start

Tested on Ubuntu with Python 3.13.5.

```bash
git clone https://github.com/bettercallcaleb/modeldarwin.git
cd modeldarwin
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
NUMBA_NUM_THREADS=4 python viewer.py
```

Open **http://127.0.0.1:8765**. The first render may take several seconds for Numba compilation.

Render an individual view from the command line:

```bash
python snapshot.py snapshots/world-794-239.npz --azimuth 90 --out view.png
```

Regression tests: `python -m unittest discover -s tests`.

## How the research system works

```mermaid
flowchart TD
    RGB["4 synchronized RGB cameras + poses"] --> BEV["Depth-supervised BEV perception"]
    RGB --> SEM["Native-resolution semantics"]
    BEV --> ACT["Guarded actor tracking"]
    BEV --> GEO["Verified vertical geometry + gated TSDF"]
    SEM --> ROAD["Road and sidewalk evidence"]
    SEM --> PAINT["Observed road paint"]
    ACT --> STATE["Persistent local 3D world"]
    GEO --> STATE
    ROAD --> STATE
    PAINT --> STATE
    STATE --> NPZ["Portable world snapshot"]
    NPZ --> VIEW["CPU renderer / free-view explorer"]
```

The published renderer consumes the final saved world state. Unknown surfaces stay gray rather than being filled with invented geometry.

## What worked. What didn't.

We publish the experiments that failed as well as the ones we kept. The goal is to make the engineering path shorter for anyone building a similar system.

| Tested method | Evidence from our synthetic benchmark |
|---|---|
| Topology-diverse BEV training | Strict actor F1: 56.45% → 61.83% on new topology |
| Verified static evidence | Correct static surface: 42.02% → 64.27% on complex scenes |
| Boundary-aware road segmentation | Road boundary F1: 40.74% → 72.89% |
| Persistent road paint | Tolerant F1: 63.68% → 76.94% |
| Direct RGB synthesis, long actor coasting, naive voxel accumulation | Rejected or superseded |
| Small-object depth correction and dynamic triangulation | Insufficient end-to-end gains in tested settings |

These comparisons use their respective experiment denominators and are not a single benchmark score. See the detailed conditions, controls, and limitations:

- **[Technical Roadmap](docs/TECHNICAL_ROADMAP.md)** — camera geometry, network architecture, training budget, fusion and evaluation recipe.
- **[Experiment Registry](docs/EXPERIMENT_REGISTRY.md)** — 77 research records spanning novel-view synthesis, detection, tracking, geometry, depth and integration.
- **[Validation data](docs/validation.json)** — exact viewer comparisons.
- **[Provenance](docs/PROVENANCE.md)** — released files and research scope.

## Next

Package perception for independent reconstruction, audit checkpoint redistribution, explore browser-native rendering, and separately evaluate real-world inputs. This is a research project, not an autonomous driving or safety system. No affiliation with Tesla.

Apache-2.0 for the released code, generated snapshots and preview images. Third-party dependencies retain their own licenses.
