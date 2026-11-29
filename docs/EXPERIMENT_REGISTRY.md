# ModelDarwin — Experiment registry

A curated engineering record of the tested methods. Results are from our own synthetic experiments, not a general ranking of published architectures. Each row describes a distinct research stage or comparison; several stages contain multiple runs. Data and checkpoints are not bundled in this release. Refer to the [implementation recipe](TECHNICAL_ROADMAP.md) for the selected system.

**Keep** = selected component or useful foundation; **Candidate** = positive but not adopted; **Stop** = tested variant failed or did not justify further work; **Diagnostic** = experiment or privileged reference, not deployable performance. F1, IoU and recall below are percentages unless specified. MAE in RGB is normalized to [0,1]; spatial/depth errors use simulator blocks. A source-visible oracle is not a prediction.

## A. Novel-view and geometry exploration

| Experiment | Method | Main evidence | Decision |
|---|---|---|---|
| VoxelSurround V0 | Direct RGB CNN, front vs four views | 1.607M parameters, 16/4/4 train/val/test worlds, matched 12 epochs; source coverage limited | Stop direct image translation as mainline |
| V1 | Explicit voxel lift and spatial raster | 1.613M renderers, 16 epochs; matched RGB MAE control/current/history .118403/.102379/.108685 | Keep spatial conditioning, not unfiltered history |
| V2 | Small neural occupancy with height prior and depth evidence | 70,209 parameters; global solid IoU .5843 to .7534, target hit IoU .7689 to .8983; final RGB gain only 1.31% | Candidate geometry diagnostic |
| V3 | Semantic occupancy and palette rendering | 145,988 params; direct RGB MAE .17077 to .12838, first-hit material accuracy 45.36 to 71.85 | Keep semantic structure |
| V4 | Temporal stability comparison | Temporal delta error reduced about 22% but RGB MAE increased 1.49% | Stop memory-only optimization |
| V5 | Contradiction correction diagnostic | Natural-scene RGB gain only .12%; artificial stale-evidence repair did not translate to meaningful visual gain | Stop this pilot |
| V6 | Visibility-aware surface texture transport | Palette .11830, fixed transport .12979, learned gate .11550, prior frozen refiner .10982 RGB MAE | Stop texture blending as mainline |
| V7 | Continuous depth/normal residuals | Capped depth MAE coarse/depth/depth+normal 2.692/2.717/3.030; hit IoU improved but surface placement worsened | Stop |
| V8 | Joint geometry and appearance fine-tuning | Joint RGB MAE .12705 vs geometry-only .12976 and frozen historical refiner .11624 | Stop |
| V9 | Learned spatial-conditioned rendering | 1.401M, 18 epochs; RGB MAE .12791 to .11574, actor-region .15947 to .09864; output blurry | Candidate, not final renderer |
| V10 | Conditional residual flow matching | 518,891 params; deterministic .11346 vs flow8 .15284 RGB MAE, increased steps worsen output | Stop |
| NanoView P0 | Small LVSM architecture adaptation | 15.93M, patch16; same-scene held-out PSNR 21.409 dB, insufficient detail | Diagnostic |
| P1 | LVSM patch8/16 and VGG loss | Matched 4,000 updates; P8-MSE .04932 vs P16-MSE .05488 held-out MAE; perceptual loss sharpens wrong detail | Stop single-scene tuning |
| P2 | LVSM cross-world evaluation | 40/4/12 scenes; P16-VGG/P8-MSE MAE .11814/.11836 vs frozen V9 .10438 | Stop this configuration |
| P3 | Temporal parallax, equal input count controls | Four 2,000-update models; current4/mixed4/repeat8/history8 MAE .12263/.12539/.12686/.12846; privileged extra geometry helps | Stop this learned temporal renderer |
| P4 | MVSplat-inspired plane sweep correspondence | Static depth MAE baseline/raw sweep/conservative fusion 1.658/4.334/1.544 on reused development | Candidate depth improvement only |
| P5 | Geometry transfer to target view | Fused4 RGB MAE .11131 vs mono4 .11226, frozen V9 .10499; no visual breakthrough | Stop |
| P6 | Surface meshes and Depth Anything V2 Small | True-depth mesh oracle improves transport; unadapted depth model worsens target MAE .11407 to .11898 even with pose alignment | Diagnostic; stop this substitution |
| P7 | Full pretrained DepthSplat and temporal neighbors | Default2/temporal2 RGB MAE .23710/.21926; frozen V9 .10499 | Stop as mainline |
| P8 | Parameter-efficient DepthSplat adaptation | 96-step budget; adapted temporal MAE .12377 vs pretrained .21926, still worse than frozen V9 | Candidate, not adopted |
| P9 | Frozen-depth Gaussian head and alpha completion | Geometry-preserving head .16816, blind .13126, alpha-aware .12986 vs prior adapted .12377 RGB MAE | Stop |
| P10 | Metric DepthSplat and VGGT | VGGT 280/518 depth MAE 2.975/2.280 but RGB .20819/.26194; metric temporal .12031 vs frozen mono .11429 | Stop unadapted model substitution |

The named third-party approaches were tested in specific small-data settings, with adaptation and input-distribution limitations. These are not claims of failure of the original papers. No third-party source or model weights are redistributed here.

## B. Street benchmark, detection and tracking

| Stage | Method | Main evidence | Decision |
|---|---|---|---|
| P11 | Synchronized street capture and visibility | Four 120-frame worlds; privileged current/8s visibility 66.98/94.16 | Diagnostic |
| P12 | Exact source-depth mesh and plane-aware rendering | Four smoke worlds; current/8s plane-aware correct surface 76.01/88.64 | Diagnostic |
| P13 | Learned source depth vs calibrated road-only projection | Predicted generic depth produces severe distortion; road-only projection 82.63/85.10/85.01 road IoU current/2s/8s | Keep ground geometry |
| P14 | Building silhouette hull | Early smoke building IoU 50.47, different domain from later street tests | Candidate only |
| P15 | RGB LUT dynamic detection | Moving recall 46.47 to 55.88, true-depth oracle 98.53; visible-match fraction 26.69 | Stop heuristic as final detector |
| P16 | Motion consistency and duplicate suppression | Two fresh worlds: recall sacrificed for precision, no uniform gain | Stop this filter |
| P17 | Single vs temporal object CNN | 713,392 parameters; 32/8/2 scene split; heuristic/single/temporal source F1 45.55/67.70/71.70 | Keep learned detector |
| P18 | Guarded short coasting | Four fresh 12 Hz streets; raw/short/long/Guard target F1 61.61/55.18/46.56/62.88; drop 12.60 to 7.54 | Keep Guard |
| P19 | Multi-rate runtime | 190.24 to 38.27 ms compute, target F1 unchanged; small mask/road loss | Keep 3 Hz static, 12 Hz dynamic |
| P20 | Diverse data vs replay; LUT robustness | New source F1 frozen/replay/mixed 45.30/48.06/60.24; color LUT unstable | Keep diversity, replace LUT |
| P21 | Spatial semantic segmentation | 174,383 params; new road IoU 23.28/24.29/75.42 for old LUT/mixed LUT/learned | Keep |
| P22 | Local RGB+pose streaming | 960 frames; serial/pipelined output hashes identical; software capture bottleneck ~8 FPS | Diagnostic |
| P23 | Hardware capture on 3060/4090 | Earlier P21 runtime reaches nominal 12 Hz, mean 49.90/47.09 ms submission; no proven dual-GPU speed advantage | Keep hardware capture option |
| P24 | Detector oracle attribution | Entity mask IoU baseline 46.49, true state with predicted associations 69.91, current-visible oracle 79.38 | Diagnostic |
| P25 | Metric regression loss and wider CNN | Fresh strict F1 frozen/control/metric/wide 44.43/43.88/45.02/41.77 | Candidate metric loss, reject width-only scaling |
| P26 | Calibrated bearing and temporal geometry | Confirmation strict F1 34.50/34.58/35.06 baseline/geometry/temporal | Stop |
| P27 | LSS/BEVDepth-inspired explicit-depth BEV | 0.921M; 32/8 train/val worlds; fresh strict F1 P21/latent/supervised 41.36/32.99/51.37; supervised depth MAE .69 vs latent 15.67 | Keep explicit depth supervision |
| P28 | Gaussian center heatmaps | Matched 48 epochs; P27/Gaussian fresh F1 52.83/55.58; grid limits coverage | Keep Gaussian targets |
| P29 | Larger BEV, short training | 32.12M, 12 epochs, peak reserved 10,092 MiB; fresh F1 P28/large 53.88/37.23 | Stop undertrained variant |
| P30 | Extended large BEV training | 37 additional epochs to 48; fresh F1 45.86 to 57.24 | Keep capacity with sufficient training |
| P31 | Larger training set | 128 train/16 val, 12 additional epochs; fresh F1 65.77 to 75.28; no matched replay control | Keep as foundation |
| P32 | Longer instance-state retention | Fresh F1 67.11/67.36/67.49, precision 90.84/87.75/86.22; long state not adopted | Stop |
| P33 | Learned temporal BEV residual head | 0.832M, six epochs; fresh F1 68.26 to 69.82, precision 91.41 to 83.40, IDs worsen | Candidate only |
| P34 | Motion-aligned temporal BEV | .979M, six epochs; fresh F1 69.24 to 73.69, improved ID count, but later fails topology shift | Candidate only |
| P35 | Learned association and quality MLPs | Two 47,233-param MLPs; fresh F1 69.24 baseline vs 68.25 full bank | Stop |
| P36 | Independent-layout 60s stress test | Two 720-frame sequences; P31/P34 F1 47.26/43.97 | Diagnostic; expose distribution shift |
| P37 | Matched topology-diverse training | 64 scenes/arm, six epochs; fresh P31/replay/mixed F1 45.23/48.50/62.32, long 47.26/51.47/64.68 | Keep diversity |
| P38 | Cross-topology expansion | 128 scenes/arm, six epochs; new topology P37/replay/mixed F1 56.45/56.19/61.83; old layout 70.70/70.60/69.52 | Keep mixed; retain regression caveat |
| P39 | Detection failure attribution | 14 reused scenes; complex current-visible in-grid recall 63.47; near/far recall 97.56/24.93; top24 cap not binding | Diagnostic |
| P40 | Matched shallow spatial feature injection | Four epochs, 64 worlds; P38/pooled/spatial F1 61.83/60.90/61.12; small-object recall worsens | Stop |

## C. Static world, road semantics and road markings

| Stage | Method | Main evidence | Decision |
|---|---|---|---|
| P41 | Naive predicted voxel integration and oracle factorial | Complex baseline/pred voxel/GT voxel/GT raster correct surface 42.02/36.99/51.07/73.29; long predicted voxel premature hits 46.59 | Stop naive accumulation |
| P42 | Verified ground and vertical voxel evidence | 8 reused worlds, 2,160 frames; complex correct surface 42.02 to 64.27, long 41.10 to 70.05; premature 3.20 to 1.97 and 8.05 to 3.68 | Keep |
| P43 | Facade observation | Building IoU 9.54 to 43.78, premature 1.97 to 7.33 | Stop |
| P44 | Dedicated static depth residual | 684,145 params, 640 updates/arm; validation building MAE native/control/targeted 2.795/1.921/1.751; mesh increases premature hits | Keep depth, reject mesh integration |
| P45 | Projective gated TSDF | Complex building IoU 9.54 to 12.91, premature 1.97 to 2.18; long 31.60 to 39.22, premature 3.68 to 4.59 | Keep conservative candidate |
| P46 | Continuous calibrated surface weighting | Complex/long building IoU weighted 11.12/37.88 vs gated 12.91/39.22; slightly fewer premature hits | Candidate only |
| P47 | Structural facade patches | Complex/long IoU 13.49/39.97 vs 12.91/39.22, false near hits increase | Stop |
| P48a | Privileged complete building primitives | Complex/long causal shape oracle IoU 94.53/95.10 vs gated 12.91/39.22; not predictive | Diagnostic |
| P48b | Predicted structural building fit | Complex/long building IoU 14.19/41.08 vs 12.91/39.22; premature hits increase | Stop building-specific tuning |
| P49 | Soft valid-camera ground fusion | Complex/long road IoU 86.13 to 86.81 /89.32 to 89.95; boundary 38.01 to 40.74 /52.03 to 54.47 | Keep |
| P50a | Semantic/depth factorial oracle | True semantics/confidence alone lifts complex/long boundary F1 40.74 to 77.87 /54.47 to 85.14; depth alone inconsistent | Diagnostic |
| P50b | Native road segmentation, boundary-weighted CE | 64/28 scenes, 240 updates each; complex/long road IoU 86.81 to 92.43 /89.95 to 95.01; boundary F1 40.74 to 72.89 /54.47 to 83.67 | Keep |
| P51 | Fresh road-family verification | 4 worlds, 480 frames; road IoU 82.24 to 89.00, sidewalk 43.24 to 62.39, boundary F1 33.76 to 62.85 | Keep P50b |
| P54a | Sparse road-marker observations | Four reused P51 worlds; single/persistent precision 97.74/92.59, matched center error 0.140/0.099 blocks; current vs cumulative recall denominators differ | Candidate, local diagnostic |
| P54b | Dense road-paint evidence | 4 worlds, 480 frames; single/persistent/oracle tolerant F1 63.68/76.94/84.56; persistent exact IoU 38.86 | Keep binary paint, not topology |

P50 metrics use a ground-only denominator and merge curb into sidewalk. P54b uses two-pixel tolerance for F1; exact pixel IoU is a separate metric. These are not directly comparable to early all-surface road IoU. Ground truth used in diagnostic arms does not enter predictive runtime.

## D. Small objects and limits of depth

| Stage | Method | Main evidence | Decision |
|---|---|---|---|
| P52 | Weak detection rescue with semantic/depth support | P51 Guard/rescue F1 67.44/68.74, pedestrian recall 40.55/46.10; complex gain gate fails | Candidate only |
| P53a | Image-space pedestrian bottom-ray geometry | P51/complex pedestrian recall baseline 40.55/55.43, predicted 41.68/56.09, true masks/depth 44.56/56.74 | Stop |
| P53b | Supervised image-space center and range | 186,100/192,723 params, 960 updates/arm; dense raises P51 ped recall to 49.49 but precision falls to 75.68; conditional range MAE 3.534 vs .107 with true depth | Stop |
| P53c | Learned bearing with weak BEV and posterior ranking | P51/complex ped recall 46.30/57.32 vs 40.55/55.43; only one group's gates pass | Candidate only |
| P53d | Causal temporal triangulation | 3-second learned-bearing constant-velocity fit within one block in 20.05% of eligible P51 observations vs 92.26% with privileged known motion; true identity grouping in both | Stop this fit; local diagnostic |
| P55a | Color masks, depth and height priors for roadside objects | Persistent precision/recall 10.70/13.25; true masks+pred depth 11.00/13.19, pred masks+true depth 44.94/56.71, both true 97.60/63.86 | Stop |
| P56a | Exact-depth spatial downsampling audit | 64 to 128 resolution: pedestrian median instance depth error mean 4.93 to 2.16, sign 21.94 to 5.96 blocks; signal sample only 13 | Diagnostic, not learned-model upper bound |
| P56b | Native residual foreground depth head | 477,729 params, 44/18 worlds, 220 updates/arm; mean class MAE 4.709/4.516/4.106 native/control/targeted; facility P/R 16.07/24.99, actor F1 drops | Stop |

The common finding is that small-object range remains unreliable even when a better 2D mask is supplied. The P55 color classifier also produces false positives. Do not infer real-world signal-state recognition or a general impossibility of monocular depth.

## E. Integrated system

| Stage | Method | Main evidence | Decision |
|---|---|---|---|
| P57a | Unified causal update and independent render | 4 sequences, 1,320 frames; fresh paint F1 79.75/81.71, static correct surface 72.86/77.57; 10 state invariance checks | Keep |
| P57b | Portable CPU snapshot renderer | 4 snapshots, 36/36 exact view reproduction tests; warmed local HTTP 33 ms, no PyTorch/GPU required | Released |

## Evaluation notes

Fresh worlds are scene-disjoint from the associated training data but remain in the same synthetic rendering domain. Reused development scenes are explicitly not independent holdouts. Some early experiments use different center matching, image metrics, or sampling rates; compare within rows rather than across the registry. Most models were trained with one seed, and repeated observations are correlated. Counts are not independent statistical replicates. These results are not real-road safety or live-deployment evidence. The public repository provides viewer-level reproducibility today; the roadmap is sufficient for an independent engineering implementation but not exact retraining. The registry is a curated disclosure of evaluated techniques, not a complete archive of private development history.
