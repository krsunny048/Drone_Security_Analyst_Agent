from pathlib import Path
import pytest
import app, vision, aerial
from policies import process, Policy
from analyst import initial


def test_unavailable_demo(tmp_path, monkeypatch):
    monkeypatch.setattr(aerial, "ROOT", tmp_path)
    assert not any(d["ready"] for d in aerial.catalog())
    with pytest.raises(app.HTTPException) as exc:
        app.demo("parking", app.DemoConfig(), app.BackgroundTasks())
    assert exc.value.status_code in (404, 503)


def test_temporal_reset():
    state = initial()
    for i in range(25):
        f = dict(
            tick=i,
            seconds=i / 2,
            sourceFrame=i * 15,
            location="Video view",
            capturedAt=f"2026-01-02T00:00:{i:02d}Z",
            connection="Online",
            battery=90,
            altitudeM=12,
            description="test fixture",
            objects=(
                [] if i == 3 else [dict(trackId="V1", kind="person", action="present")]
            ),
        )
        process(state, f, 5, Policy().model_dump())
    assert [(a["rule"], a["startTick"], a["triggerTick"]) for a in state["alerts"]] == [
        ("Sustained visibility", 4, 24)
    ]


@pytest.mark.parametrize("key", list(aerial.DEMOS))
def test_csv(key):
    import json

    if not aerial.clip(key).exists():
        pytest.skip("local noncommercial dataset not installed")
    meta = json.loads(aerial.clip(key).with_suffix(".json").read_text())
    data = aerial.readings(key)
    assert len(data) == meta["frames"]
    assert all(
        r["simulated"] and abs(r["seconds"] - t / meta["fps"]) < 1e-7
        for t, r in enumerate(data)
    )


@pytest.mark.skipif(
    not vision.available() or not vision.aerial_available(),
    reason="optional CPU detectors",
)
@pytest.mark.parametrize("model", ["visdrone", "yolox"])
def test_demo_worker(tmp_path, monkeypatch, model):
    import cv2, numpy as np
    from fastapi.testclient import TestClient

    monkeypatch.setattr(app, "DB", str(tmp_path / "demo.db"))
    path = tmp_path / "demo.avi"
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (160, 120))
    for _ in range(10):
        out.write(np.zeros((120, 160, 3), np.uint8))
    out.release()
    monkeypatch.setattr(aerial, "clip", lambda _: path)
    monkeypatch.setattr(aerial, "csv_path", lambda _: path)
    monkeypatch.setattr(
        aerial,
        "readings",
        lambda _: [dict(seconds=0, location="Test", battery=15, altitudeM=23)],
    )
    with TestClient(app.app) as client:
        r = client.post("/api/v1/demos/traffic", json={"model": model})
        assert r.status_code == 202
        data = client.get("/api/v1/runs/" + r.json()["id"]).json()
        assert data["status"] == "completed" and path.exists()
        assert [f["sourceFrame"] for f in data["frames"]] == [0, 5]
        assert all(f["simulated"] and not f["objects"] for f in data["frames"])
        csv_data = client.get("/api/v1/runs/" + data["id"] + "/telemetry.csv")
        assert csv_data.text.count("SIMULATED") == 2
        url = data["frames"][0]["image"]
        assert client.get(url).headers["content-type"] == "image/jpeg"
        assert TestClient(app.app).get(url).status_code == 404
        assert data["alerts"][0]["rule"] == "Low battery"
        assert data["progress"]["model"] == model
