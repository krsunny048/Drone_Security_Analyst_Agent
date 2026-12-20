"""Stanford Drone Dataset excerpts, local noncommercial use only."""

import csv, json, math, subprocess, shutil
from pathlib import Path

ROOT = Path("datasets")
DEMOS = {
    "traffic": ("Nexus road traffic", "nexus4"),
    "walkway": ("Pedestrian activity", "nexus3"),
    "parking": ("Parking area", "nexus5"),
}


def clip(key):
    return ROOT / "videos" / (key + ".mp4")


def csv_path(key):
    return ROOT / "telemetry" / (key + ".csv")


def catalog():
    return [
        dict(
            id=k,
            title=name,
            source=src,
            ready=clip(k).is_file() and csv_path(k).is_file(),
        )
        for k, (name, src) in DEMOS.items()
    ]


def readings(key):
    with csv_path(key).open() as stream:
        rows = list(csv.DictReader(stream))
    return [
        dict(
            seconds=float(x["seconds"]),
            location=x["location"],
            altitudeM=float(x["altitudeM"]),
            battery=int(x["battery"]),
            speed=float(x["speed"]),
            heading=int(x["heading"]),
            simulated=True,
        )
        for x in rows
    ]


def prepare(key):
    import cv2

    name, src = DEMOS[key]
    source = ROOT / "raw" / (src + ".mov")
    c = cv2.VideoCapture(str(source))
    assert c.isOpened(), src
    fps = c.get(5)
    total = int(c.get(7))
    w, h = int(c.get(3)), int(c.get(4))
    c.release()
    count = min(total, round(24 * fps))
    start = total - count
    ff = shutil.which("ffmpeg") or "node_modules/@ffmpeg-installer/win32-x64/ffmpeg.exe"
    clip(key).parent.mkdir(exist_ok=True, parents=True)
    csv_path(key).parent.mkdir(exist_ok=True, parents=True)
    subprocess.run(
        [
            ff,
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            "-an",
            "-vf",
            f"trim=start_frame={start}:end_frame={total},setpts=PTS-STARTPTS,pad=ceil(iw/2)*2:ceil(ih/2)*2:0:0",
            "-vsync",
            "0",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "veryfast",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(clip(key)),
        ],
        check=True,
    )
    c = cv2.VideoCapture(str(clip(key)))
    assert int(c.get(7)) == count and abs(c.get(5) - fps) < 0.01
    c.set(cv2.CAP_PROP_POS_FRAMES, count // 2)
    ok, img = c.read()
    assert ok
    cv2.imwrite(
        str(clip(key).with_suffix(".jpg")), cv2.resize(img, (int(420 * w / h), 420))
    )
    c.release()
    with csv_path(key).open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(
            [
                "source",
                "frame",
                "seconds",
                "location",
                "altitudeM",
                "speed",
                "heading",
                "battery",
            ]
        )
        for i in range(count):
            t = i / fps
            writer.writerow(
                [
                    "SIMULATED",
                    i,
                    f"{t:.9f}",
                    name,
                    round(24 + 0.5 * math.sin(t / 4), 2),
                    round(1 + 0.2 * math.cos(t), 2),
                    round(90 + 5 * math.sin(t / 6)),
                    92 - int(t / 10),
                ]
            )
    meta = dict(
        scene=src,
        sourceStart=start,
        sourceCount=total,
        frames=count,
        fps=fps,
        width=w,
        height=h,
        seconds=count / fps,
    )
    clip(key).with_suffix(".json").write_text(json.dumps(meta, indent=2))
    print(key, meta, flush=True)


if __name__ == "__main__":
    import sys

    for key in sys.argv[1:] or DEMOS:
        prepare(key)

