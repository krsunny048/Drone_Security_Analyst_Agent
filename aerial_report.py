"""Build an auditable local comparison from the per-clip measurement file."""

import json, platform
from pathlib import Path
from aerial import clip, DEMOS
import cv2, onnxruntime, vision, supervision

rows = json.loads(Path("experiments/aerial.json").read_text())
assert {(r["clip"], r["model"]) for r in rows} == {
    (k, m) for k in DEMOS for m in ("yolox", "visdrone")
}


def fmt(n):
    return "—" if n is None else f"{n:.3f}"


def aggregate(model, kind=None):
    cases = [x for x in rows if x["model"] == model]
    metrics = [
        d for x in cases for k, d in x["metrics"].items() if not kind or k == kind
    ]
    tp, fp, fn, tracked, switches = [
        sum(d[k] for d in metrics) for k in ("tp", "fp", "fn", "tracked", "switches")
    ]
    total = sum(x["samples"] for x in cases)
    return [
        tp,
        fp,
        fn,
        fmt(tp / (tp + fp) if tp + fp else None),
        fmt(tp / (tp + fn)),
        fmt(2 * tp / (2 * tp + fp + fn)),
        tracked,
        switches,
        round(sum(x["msPerSample"] * x["samples"] for x in cases) / total, 1),
    ]


lines = [
    "# Aerial video benchmark",
    "",
    "See [footage provenance and usage limits](FOOTAGE.md) and [raw results](../experiments/aerial.json). The benchmark runs locally using OpenCV "
    + cv2.__version__
    + ", ONNX Runtime "
    + onnxruntime.__version__
    + ", supervision "
    + supervision.__version__
    + " and Python "
    + platform.python_version()
    + " on "
    + platform.system()
    + ".",
    "",
    "## Pooled measurements",
    "",
    "| Model | Target | TP | FP | FN | Precision | Recall | F1 | Matched track samples | ID changes | Mean ms / frame |",
    "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for model in ("yolox", "visdrone"):
    for kind in (None, "person", "vehicle"):
        lines.append(
            "| "
            + " | ".join(map(str, [model, kind or "Both", *aggregate(model, kind)]))
            + " |"
        )
lines.extend(
    [
        "",
        "## Per clip",
        "",
        "| Clip | Model | Samples | Person F1 | Vehicle F1 | Tracker IDs | Mean ms / frame |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
)
for r in rows:
    lines.append(
        "| "
        + " | ".join(
            map(
                str,
                [
                    r["clip"],
                    r["model"],
                    r["samples"],
                    fmt(r["metrics"]["person"]["f1"]),
                    fmt(r["metrics"]["vehicle"]["f1"]),
                    r["uniqueTrackerIDs"],
                    r["msPerSample"],
                ],
            )
        )
        + " |"
    )
lines.extend(
    [
        "",
        "## Sampling and scoring",
        "",
        "Both adapters read the same transcoded frames at 2 samples/s. Each uses four overlapping crops, 0.20 minimum reported confidence, 0.45 class-aware NMS and ByteTrack. YOLOX Tiny uses 416 px input and VisDrone YOLO11n uses 640 px. Mean time includes preprocessing, detection, suppression and tracking. It excludes decoding, scoring, model initialization, storage, rendering and HTTP. Times are one local run. They are not a server capacity estimate.",
        "",
        "Original SDD labels are aligned using each clip's sourceStart. SDD lost boxes are excluded. Occluded and interpolated boxes remain. Person predictions are evaluated against pedestrians and vehicle predictions against cars and buses. Car, van, truck and bus predictions are pooled. Bikes, riders, carts and skaters do not count as targets. Predictions of a person on a bike may therefore be false positives. Tracker ID totals in this table include only people and pooled motor vehicles. The interface also counts motorcycles, tricycles and bicycles.",
        "",
        "Detector metrics are computed before tracking. Score-sorted predictions are matched one-to-one by category with IoU at least 0.50. TP, FP and FN count sampled boxes, not unique people or vehicles. F1 is micro-averaged across boxes. A dash means no denominator. Matched track samples count correctly localized tracker outputs. ID changes count changes since the previous matched ID for an annotation, including after gaps. These diagnostics are not standard IDF1 or HOTA.",
        "",
        "The three clips share one campus setting. Differences include training data, architecture, resolution, calibration and runtime. A single threshold and three adjacent scenes do not establish general superiority. The benchmark does not validate security policies or simulated flight data. Use independent locations and annotated track sequences before choosing a production model.",
        "",
        "## Source alignment",
        "",
    ]
)
for k in DEMOS:
    metadata = json.loads(clip(k).with_suffix(".json").read_text())
    lines.append(
        f"- {k} uses {metadata['scene']} from source frame {metadata['sourceStart']} through {metadata['sourceCount']-1}, {metadata['frames']} frames at {metadata['fps']:.3f} FPS ({metadata['seconds']:.2f} s)."
    )
Path("docs/AERIAL_BENCHMARK.md").write_text("\n".join(lines) + "\n", encoding="utf8")
print("\n".join(lines[8:14]))

with Path("docs/AERIAL_BENCHMARK.md").open("a",encoding="utf8") as out:
    out.write("""
## Interpretation

The selected specialist was EdgeFirst VisDrone YOLO11n. The general model was COCO YOLOX Tiny. The specialist had better vehicle F1 in this run. It was slower and had many false positives. It produced only three correctly localized person boxes and zero matched person track samples at IoU 0.50. The walkway example demonstrates missed and unstable localization rather than verified individual behavior. Inspect source footage before interpreting any alert.

An earlier exploratory VisDrone YOLOv9 preview trial is preserved in experiments/preview.json. It localized no pedestrian boxes at this threshold. The second specialist was selected after inspecting these scenes, so the reported scores are exploratory and require independent validation. These short examples cannot isolate the effect of pretraining from resolution and architecture.
""")
