"""Optional CPU-only local video path. No model downloads at runtime."""

import importlib.util, sys, os, math, base64, threading
from pathlib import Path
from detectors import Detector, NAMES, aerial_available
from datetime import datetime, timezone, timedelta

if Path(".tracker/supervision").is_dir():
    sys.path.append(str(Path(".tracker").resolve()))
MODEL = Path("yolox_tiny.onnx")
lock = threading.Lock()


def available():
    return (
        os.getenv("ENABLE_VIDEO", "1") == "1"
        and MODEL.exists()
        and all(importlib.util.find_spec(x) for x in ("cv2", "supervision", "numpy"))
    )


def samples(file, fps, confidence, telemetry, model="yolox", tiles=1, demo=None):
    import cv2, numpy as np

    capture = cv2.VideoCapture(file)
    try:
        rate = capture.get(cv2.CAP_PROP_FPS)
        total = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if (
            not capture.isOpened()
            or not 0 < rate <= 240
            or not 1 <= total <= rate * 120
            or capture.get(3) * capture.get(4) > 3840 * 2160
        ):
            raise ValueError("Unsupported or corrupted video (max 120 s, 4K)")
        yield dict(
            sourceFrames=total,
            sourceFPS=rate,
            model=model,
            tiles=tiles,
            demo=demo,
            sampleFPS=min(rate, fps),
            confidence=confidence,
            expected=min(120, math.ceil(total * min(fps, rate) / rate)),
        )
        import supervision as sv

        detector = Detector(model)
        tracker = sv.ByteTrack(
            frame_rate=max(1, fps),
            track_activation_threshold=confidence,
            lost_track_buffer=60,
        )
        start = datetime.now(timezone.utc)
        t = 0
        for i in range(total):
            if not capture.grab():
                break
            if i / rate + 1e-6 < t / min(rate, fps):
                continue
            ok, image = capture.retrieve()
            if not ok:
                break
            h, w = image.shape[:2]
            det = detector.detect(image, tiles)
            tracked = tracker.update_with_detections(det)
            objects = []
            for box, _, c, k, identity, _ in tracked:
                if c < confidence:
                    continue
                objects.append(
                    dict(
                        trackId="V" + str(identity),
                        kind=NAMES[int(k)],
                        attributes="",
                        action="present",
                        confidence=round(float(c), 3),
                        box=np.clip(box / [w, h, w, h], 0, 1).tolist(),
                    )
                )
            seconds = i / rate
            match = next(
                (x for x in reversed(telemetry) if x["seconds"] <= seconds + 1e-8), None
            )
            f = dict(
                location="Video view",
                battery=95 - int(seconds / 4),
                altitudeM=12,
                connection="Online",
                heading=None,
                speed=None,
                gps=None,
                simulated=True,
            )
            if telemetry:
                if match and seconds - match["seconds"] <= 2:
                    f.update(match, simulated=bool(demo))
                else:
                    f.update(
                        battery=None,
                        altitudeM=None,
                        connection="Missing",
                        simulated=bool(demo),
                    )
            if "battery" in f and f["battery"] is not None:
                f["battery"] = int(f["battery"])
            f["telemetrySource"] = "Simulated" if f["simulated"] else "User provided"
            shape = min(1, 800 / max(h, w))
            thumb = cv2.resize(image, (max(1, int(w * shape)), max(1, int(h * shape))))
            f.update(
                tick=t,
                sourceFrame=i,
                seconds=seconds,
                capturedAt=(start + timedelta(seconds=seconds)).isoformat(),
                objects=objects,
                description=" | ".join(
                    o["trackId"] + " " + o["kind"] + " present" for o in objects
                )
                or "No confirmed tracks",
                image=base64.b64encode(
                    cv2.imencode(".jpg", thumb, [cv2.IMWRITE_JPEG_QUALITY, 70])[1]
                ).decode(),
            )
            yield f
            t += 1
            if t >= 120:
                break
        if not t:
            raise ValueError("Video has no decodable frames")
    finally:
        capture.release()
