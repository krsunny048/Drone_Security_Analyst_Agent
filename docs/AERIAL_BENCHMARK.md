# Aerial video benchmark

See [footage provenance and usage limits](FOOTAGE.md) and [raw results](../experiments/aerial.json). The benchmark runs locally using OpenCV 5.1.0, ONNX Runtime 1.20.1, supervision 0.25.1 and Python 3.12.4 on Windows.

## Pooled measurements

| Model | Target | TP | FP | FN | Precision | Recall | F1 | Matched track samples | ID changes | Mean ms / frame |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| yolox | Both | 3 | 118 | 3241 | 0.025 | 0.001 | 0.002 | 0 | 0 | 105.0 |
| yolox | person | 0 | 12 | 2277 | 0.000 | 0.000 | 0.000 | 0 | 0 | 105.0 |
| yolox | vehicle | 3 | 106 | 964 | 0.028 | 0.003 | 0.006 | 0 | 0 | 105.0 |
| visdrone | Both | 447 | 2335 | 2797 | 0.161 | 0.138 | 0.148 | 360 | 36 | 176.1 |
| visdrone | person | 3 | 1732 | 2274 | 0.002 | 0.001 | 0.001 | 0 | 0 | 176.1 |
| visdrone | vehicle | 444 | 603 | 523 | 0.424 | 0.459 | 0.441 | 360 | 36 | 176.1 |

## Per clip

| Clip | Model | Samples | Person F1 | Vehicle F1 | Tracker IDs | Mean ms / frame |
|---|---|---:|---:|---:|---:|---:|
| walkway | yolox | 48 | 0.000 | 0.000 | 0 | 100.7 |
| walkway | visdrone | 48 | 0.002 | 0.000 | 32 | 177.9 |
| traffic | yolox | 48 | 0.000 | 0.025 | 2 | 100.5 |
| traffic | visdrone | 48 | 0.000 | 0.414 | 17 | 174.6 |
| parking | yolox | 48 | 0.000 | 0.000 | 1 | 113.9 |
| parking | visdrone | 48 | 0.000 | 0.464 | 54 | 175.9 |

## Sampling and scoring

Both adapters read the same transcoded frames at 2 samples/s. Each uses four overlapping crops, 0.20 minimum reported confidence, 0.45 class-aware NMS and ByteTrack. YOLOX Tiny uses 416 px input and VisDrone YOLO11n uses 640 px. Mean time includes preprocessing, detection, suppression and tracking. It excludes decoding, scoring, model initialization, storage, rendering and HTTP. Times are one local run. They are not a server capacity estimate.

Original SDD labels are aligned using each clip's sourceStart. SDD lost boxes are excluded. Occluded and interpolated boxes remain. Person predictions are evaluated against pedestrians and vehicle predictions against cars and buses. Car, van, truck and bus predictions are pooled. Bikes, riders, carts and skaters do not count as targets. Predictions of a person on a bike may therefore be false positives. Tracker ID totals in this table include only people and pooled motor vehicles. The interface also counts motorcycles, tricycles and bicycles.

Detector metrics are computed before tracking. Score-sorted predictions are matched one-to-one by category with IoU at least 0.50. TP, FP and FN count sampled boxes, not unique people or vehicles. F1 is micro-averaged across boxes. A dash means no denominator. Matched track samples count correctly localized tracker outputs. ID changes count changes since the previous matched ID for an annotation, including after gaps. These diagnostics are not standard IDF1 or HOTA.

The three clips share one campus setting. Differences include training data, architecture, resolution, calibration and runtime. A single threshold and three adjacent scenes do not establish general superiority. The benchmark does not validate security policies or simulated flight data. Use independent locations and annotated track sequences before choosing a production model.

## Source alignment

- traffic uses nexus4 from source frame 343 through 1061, 719 frames at 29.970 FPS (23.99 s).
- walkway uses nexus3 from source frame 343 through 1061, 719 frames at 29.970 FPS (23.99 s).
- parking uses nexus5 from source frame 343 through 1061, 719 frames at 29.970 FPS (23.99 s).

## Interpretation

The selected specialist was EdgeFirst VisDrone YOLO11n. The general model was COCO YOLOX Tiny. The specialist had better vehicle F1 in this run. It was slower and had many false positives. It produced only three correctly localized person boxes and zero matched person track samples at IoU 0.50. The walkway example demonstrates missed and unstable localization rather than verified individual behavior. Inspect source footage before interpreting any alert.

An earlier exploratory VisDrone YOLOv9 preview trial is preserved in experiments/preview.json. It localized no pedestrian boxes at this threshold. The second specialist was selected after inspecting these scenes, so the reported scores are exploratory and require independent validation. These short examples cannot isolate the effect of pretraining from resolution and architecture.
