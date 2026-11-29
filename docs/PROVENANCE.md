# Scope and provenance

The released renderer is extracted from the project's own P12, P15, P18, P41, P42, P45 and P54b research code. Repository history for the renderer components was reviewed. The released files import NumPy and Numba, with Pillow for image output; no third-party model implementation or bundled third-party assets are included. Dependencies are installed separately (NumPy BSD-3-Clause; Numba BSD-2-Clause; Pillow HPND). Their license terms are not replaced by this project's license.

The four NPZ snapshots are derived from the project's procedurally generated synthetic scenes 794 and 795, frames 96 and 239. Each contains predicted road evidence, vertical occupancy/class arrays, TSDF evidence, paint mask, actor records, camera poses and frame index. No simulator truth geometry, raw image frames, real-world recordings, names or personal records are included. They are render-only states, not resumable inference checkpoints.

The research codebase also contains separate experiments involving third-party models and implementations. Those files, all model checkpoints, source capture datasets, logs and private history are deliberately excluded from this preview. No redistribution rights for those materials are asserted here.

The validation JSON records the originating runtime versus independent CPU renderer comparison. Exact equality means reproduction of that runtime, not perfect reconstruction of ground truth. No live camera, real-road or safety validation is claimed. The local viewer is loopback-only and intended for trusted bundled snapshots; do not expose it as a public service.

The renderer and viewer are released under Apache-2.0, together with the generated snapshots and preview images.
