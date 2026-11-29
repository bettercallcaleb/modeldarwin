# ModelDarwin: a practical reconstruction recipe

This document shares the methods selected by our synthetic-road experiments, including the tradeoffs that led to them. It is an implementation guide, not a claim that ModelDarwin reproduces Tesla's proprietary architecture. The accompanying [experiment registry](EXPERIMENT_REGISTRY.md) records positive and negative findings. The public v0.1 code implements the renderer and snapshot format; the perception training code, checkpoints and capture datasets are not yet distributed. Independent implementation is possible, but exact end-to-end reproduction still requires those artifacts or equivalent replacements.

## 1. Define the task before choosing a model

Reconstruct a road-centric, low-resolution 3D scene from four synchronized RGB views and calibrated camera-to-world poses. Preserve observations in a finite spatial volume, separate moving objects from static surfaces, and render from an independent elevated camera. Do not aim for photorealistic texture synthesis. Unknown space should remain unknown.

Reference synthetic setup:
- Four co-centered 256x256 cameras, yaw offsets 0/90/180/270 degrees, 108-degree square FOV, eye height 1.65 simulator blocks, pitch -0.18 radians.
- Input at 12 Hz, previous observation 6 frames earlier for the temporal detector.
- Target B: 256x256, 68-degree FOV, 12 blocks above and 15 blocks behind the input rig. Target image and truth labels are evaluation-only.
- Camera-to-world matrices use a right-handed OpenGL camera convention; camera looks along negative Z. Axial depth is not radial distance. For pixel-center coordinates (u,v), including the half-pixel offset, camera point = ((2u/W-1)*d/f, (1-2v/H)*d/f, -d), with f=1/tan(FOV/2); transform by the known pose.
- Training-only supervision: semantic labels, axial depth, object centers, velocities and heading. Synthetic data uses known geometry, randomized road widths, lighting, material colors, independent traffic paths and multiple layout families. Use scene-disjoint train/validation groups and fresh topology tests, not random frames from the same route.

These cameras have no simultaneous stereo baseline. Historical movement helps visibility, but moving-object range is not automatically identifiable from bearing alone.

## 2. Recommended architecture

| Layer | Selected research component | Purpose |
|---|---|---|
| Dynamic perception | P38, explicit-depth temporal BEV | Vehicle/pedestrian center, velocity, heading |
| Actor state | P18 Guard | Short, confirmed coasting; suppress duplicates |
| Ground semantics | P50b native-resolution segmentation | Road, sidewalk, other ground |
| Ground geometry | P49 soft multi-camera evidence | Ground-plane projection and finite world evidence |
| Static vertical geometry | P42 | Observed/confirmed occupancy, contradiction handling |
| Thin static surfaces | P44 depth + P45 gated TSDF | Conservative building/facade geometry |
| Road paint | P54b | Observed white/yellow markings |
| World runtime | P57a | Causal update separated from render |
| Portable rendering | P57b | Public NPZ state and CPU rendering |

### 2.1 Dynamic BEV

Use a small image backbone, an explicit 56-bin axial-depth distribution, calibrated lift/splat into metric BEV, and Gaussian center targets. P38 uses a 32.118712M-parameter model, four 256x256 views at two times, 128 lift channels, 96x96 BEV cells at 0.75 blocks (72-block extent). Predict class center, metric offset, motion and heading. Decode peaks and merge nearby class-consistent detections; use a held-out validation threshold. The original detector used .35 confidence for its final Guard path.

P38 training: warm-start P37, 128 scenes per arm, 20 timestamps per scene at 2 Hz, six epochs, batch 12, BF16, AdamW with cosine learning rate .0002 to .00005, seed 38, 11,000 MiB allocator budget. Select on equal-weight macro strict F1 across old, curved and new-topology validation domains (16/8/12 scenes). Replay and diverse arms have the same scene count; diverse replaces 48 old worlds with new junction layouts. See P27-P38 in the registry for why depth supervision and data diversity mattered more than arbitrary extra capacity.

### 2.2 Guarded association

Track centers and velocity in world coordinates. At 12 Hz, extrapolate x/z by velocity/12; match same-class detections by Hungarian assignment on horizontal distance plus .08 times velocity difference. Gate at 2.2 blocks for vehicles and 1.25 for pedestrians. Blend old/new state 30/70, circularly blend yaw, retain identity. Emit new observations immediately. Coast only for 1-3 misses with at least four hits in the preceding nine frames; suppress overlapping same-class predictions within 2.1/1.0 blocks and decay confidence by .85 per miss. Remove tracks after five misses. This is a compact baseline, not an occlusion-complete tracker. Render two fixed-size cuboids per actor; use the public renderer to inspect dimensions and palette.

### 2.3 Road semantics and ground fusion

Train a lightweight 15-class spatial CNN (P21/P50b: 174,383 parameters) at native 256x256. Keep an ordinary weighted cross-entropy control and a matched boundary-aware arm. P50b used 64 training and 28 validation worlds, 3 epochs x 80 updates, batch 16, seed 50, BF16, AdamW .001, inverse-quarter-frequency weights and matched color augmentation. Multiply weights by four within two pixels of a road-to-other-ground boundary, normalize by spatial weight sum. Select by mean of road IoU, merged sidewalk IoU and edge F1.

Project valid ground rays to the calibrated ground plane. Maintain a 384x384 finite grid at .5 blocks with road / sidewalk (merge curb) / other-ground evidence. Valid views require ground class, confidence >=.65, axial distance .2-56 blocks and depth agreement within max(1.5,.12*d). Weight probabilities by confidence, frontal angle and depth agreement; normalize across valid camera evidence, not just the most frontal camera regardless of validity. P49 scores use 5p-2, clipped to [0,12]. Render the strongest positive evidence, otherwise unknown. Keep road semantics separate from vertical structure and dynamic actors. Flat ground is a synthetic prior, not a solution for slopes.

### 2.4 Vertical geometry and depth

Use predicted depth, semantics and confidence to integrate free-space and endpoint evidence in a 256x24x256 finite voxel volume at .75 blocks. Do not insert dynamic actor pixels into the static layer. Require odds >=4 and at least two agreeing observations; apply free-space contradiction checks. Keep weak and unobserved evidence out of the rendered surface. Naive voxel accumulation produced false near surfaces (P41); use P42's verified observation approach instead.

P44: 684,145-parameter residual static-depth head, using packed RGB, the frozen depth posterior and coordinate features. Matched ordinary and building-targeted losses, 64 train/28 validation worlds, 640 updates per arm. P45 uses gated projective TSDF on the same .75-block grid, truncation distance 2.25 blocks. For static building surfaces, require confidence >=.65 and depth uncertainty <=max(1.5,.16*d), and repeated support separated by at least 1.5 blocks of camera motion. Weighted signed-distance update, weight capped at 8; render supported positive-to-negative crossings with at least two observations. Free-space contradictions reduce support. This conservative choice sacrifices building completeness to avoid premature surfaces. The public renderer contains the corresponding read-only raycast.

### 2.5 Persistent road markings

Separate binary paint from road semantics. Detect yellow/white RGB contrast; require predicted road probability >=.40 and depth consistency |d_pred-d_plane| <= max(1.5,.12*d_plane). Inverse-project into a finite .20-block ground grid (960x960), considering valid views within 1-24 blocks axial depth. Add +3 for paint, -2 for visible contradiction, clip to [0,12]; confirm score >=4 and at least two positive updates. Do not treat an unobserved cell as a negative observation. Overlay only on visible road pixels with depth agreement. P54b did not classify line type or infer a lane graph. See registry for exact-vs-tolerant metrics.

## 3. Integrate and validate

Update actor detection/tracking every frame (12 Hz); update road, vertical/TSDF and paint every fourth frame (3 Hz). Render all layers against the same depth buffer, then paint only the road. Preserve unknown label 255 and gray unknown color. A render query must not mutate perception state. The public NPZ schema is a frozen render state, not a resumable inference checkpoint.

P57a used 1,320 frames: one 120-frame regression sequence, two fresh 240-frame layouts, and one 720-frame long regression sequence. Ten alternative-view queries preserved state digest and exact repeated reference render. Static/road/actor count regressions matched historical modules; tiny dynamic mask differences were recorded. Two new layouts achieved paint F1 79.75%/81.71%, correct static surface 72.86%/77.57%. Offline compute FPS 11.69-16.13; peak PyTorch reserved memory 584 MiB, map arrays 48.70 MiB. This excludes capture, file IO, scoring and encoding. The 60-second sequence had 81.36% correct static surface; its paint metric is undefined because paint was not separately labeled. P57b exported four snapshots, 177-279 KiB each, with 36/36 exact render comparisons. Run the public tests to reproduce the viewer regression.

## 4. Recommended reproduction order

1. Build the synthetic rig, capture depth and labels for training/scoring, and verify same-view projection on a plane. Establish a privileged source-depth/semantic oracle, then replace inputs with predictions.
2. Train source road segmentation and depth-supervised BEV separately. Compare matched controls and use fresh layouts before selecting a checkpoint.
3. Add the Guard tracker, ground map, confirmed vertical evidence and gated TSDF. Score surface accuracy and false near hits, not just coverage.
4. Add paint; compare current frame and persistent evidence on the same target pixels. Inspect actual rendered frames.
5. Freeze components and run a 60-second causal replay. Export and independently render world states. Verify free view queries cannot change the world.

Measure class-consistent one-to-one center matches within one block; report precision, recall, F1, drops and ID switches. Use semantic first-hit surface correctness, premature-hit rate, ground-only road/sidewalk IoU, 2-pixel boundary F1 and paint exact IoU plus tolerant F1. Never compare numbers from different denominators as if they were matched. Distinguish source-visible from hidden target objects, and predicted results from privileged oracles. Report unknown fraction, timing scope, allocator memory and actual images. Do not use simulator actor state, geometry, source truth depth, target RGB or future frames as predictive input.

## 5. What not to repeat blindly

The most informative negative results were direct RGB synthesis with insufficient geometry, uncalibrated dense accumulation, prolonged actor coasting, weak object range estimation, and training narrow foreground depth heads without end-to-end quality gains. Small-object range and semantic discrimination remain open problems. The registry explains why we stopped each pilot rather than scaling it indefinitely. Results are synthetic, often single-seed and development-set based; they do not establish that these technique families fail universally.
