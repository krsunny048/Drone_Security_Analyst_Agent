"""Matched detections and tracker outputs vs SDD ground truth. No labels enter inference."""

import collections, json, time, sys
from pathlib import Path
import vision
from aerial import DEMOS, clip, ROOT
from detectors import Detector, NAMES
import cv2, numpy as np, supervision as sv

LABELS = {"Pedestrian": "person", "Car": "vehicle", "Bus": "vehicle"}


def target(name):
    return "vehicle" if name in ("car", "van", "truck", "bus") else name


def annotations(meta):
    rows = collections.defaultdict(list)
    for line in (ROOT / "raw" / (meta["scene"] + ".txt")).read_text().splitlines():
        tid, x1, y1, x2, y2, frame, lost, occ, interp, kind = line.split()
        category = LABELS.get(kind.strip('"'))
        if category and lost == "0":
            rows[int(frame) - meta["sourceStart"]].append(
                (category, np.array([x1, y1, x2, y2], float), tid)
            )
    return rows


def iou(a, b):
    area = lambda d: np.prod(np.maximum(d, 0))
    hit = area(np.minimum(a[2:], b[2:]) - np.maximum(a[:2], b[:2]))
    return hit / max(1, area(a[2:] - a[:2]) + area(b[2:] - b[:2]) - hit)


def match(gt, pred, limit=0.5):
    used = set()
    correct = []
    for score, box, track in sorted(pred, key=lambda x: -x[0]):
        best = max(
            ((iou(box, b), i) for i, (b, _) in enumerate(gt) if i not in used),
            default=(0, -1),
        )
        if best[0] >= limit:
            used.add(best[1])
            correct.append((gt[best[1]][1], track))
    return correct


def evaluate(model, key, tiles=2, threshold=0.20, fps=2):
    m = json.loads(clip(key).with_suffix(".json").read_text())
    labels = annotations(m)
    cap = cv2.VideoCapture(str(clip(key)))
    detector = Detector(model)
    tracker = sv.ByteTrack(
        frame_rate=fps, track_activation_threshold=threshold, lost_track_buffer=60
    )
    n = 0
    metrics = {
        k: dict(tp=0, fp=0, fn=0, tracked=0, switches=0) for k in ("vehicle", "person")
    }
    seen = {}
    ids = set()
    lat = []
    for i in range(m["frames"]):
        assert cap.grab()
        if i / m["fps"] + 1e-6 < n / fps:
            continue
        ok, image = cap.retrieve()
        assert ok
        t = time.perf_counter()
        det = detector.detect(image, tiles)
        tr = tracker.update_with_detections(det)
        lat.append(time.perf_counter() - t)
        for k, r in metrics.items():
            gt = [(b, j) for category, b, j in labels[i] if k == category]

            def predictions(rows):
                return [
                    (c, b, tid)
                    for b, _, c, cl, tid, _ in rows
                    if c >= threshold and target(NAMES[cl]) == k
                ]

            pred = predictions(det)
            tp = len(match(gt, pred))
            r["tp"] += tp
            r["fp"] += len(pred) - tp
            r["fn"] += len(gt) - tp
            confirmed = predictions(tr)
            ids.update(int(tid) for _, _, tid in confirmed)
            for truth, tid in match(gt, confirmed):
                r["tracked"] += 1
                if truth in seen and seen[truth] != tid:
                    r["switches"] += 1
                seen[truth] = tid
        n += 1
    cap.release()
    for r in metrics.values():
        for key2, den in [
            ("precision", r["tp"] + r["fp"]),
            ("recall", r["tp"] + r["fn"]),
            ("f1", 2 * r["tp"] + r["fp"] + r["fn"]),
        ]:
            r[key2] = (
                round(r["tp"] * (2 if key2 == "f1" else 1) / den, 4) if den else None
            )
    return dict(
        clip=key,
        model=model,
        tiles=tiles,
        threshold=threshold,
        sampleFPS=fps,
        samples=n,
        uniqueTrackerIDs=len(ids),
        msPerSample=round(1000 * sum(lat) / n, 1),
        metrics=metrics,
    )


if __name__ == "__main__":
    path = Path("experiments/aerial.json")
    results = []
    for key in sys.argv[1:] or DEMOS:
        for model in ("yolox", "visdrone"):
            result = evaluate(model, key)
            results.append(result)
            print(result, flush=True)
            path.write_text(json.dumps(results, indent=2))
