import pytest
import app
from analyst import sample, initial, reduce_frame, parse


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "DB", str(tmp_path / "test.db"))
    app.setup()


def replay(name="night", dwell=5):
    state = initial()
    for t in range(24):
        reduce_frame(state, sample(name, t), dwell)
    return state


@pytest.mark.parametrize(
    "name,dwell,ticks",
    [
        ("night", 5, [9, 13]),
        ("night", 6, [13]),
        ("brief", 5, []),
        ("day", 5, [13]),
        ("night", 2, [6, 13]),
    ],
)
def test_policy(name, dwell, ticks):
    state = replay(name, dwell)
    assert [a["triggerTick"] for a in state["alerts"]] == ticks
    assert state["visits"]["T1"] == [0, 18]


def test_parser():
    assert parse("Clear") == ([], "parsed")
    assert parse("mystery")[1] == "unknown"
    assert len(parse(sample("night", 20)["description"])[0]) == 2
    with pytest.raises(ValueError):
        parse("P1 person present | P1 person exits")


def test_interrupted():
    state = initial()
    for t in range(10):
        f = sample("night", t)
        if t == 7:
            f["description"] = "Clear"
        reduce_frame(state, f, 5)
    assert not state["alerts"]


def test_index(db):
    rid = app.create(app.Run())["id"]
    other = app.create(app.Run())["id"]
    with app.database(True) as conn:
        for _ in range(23):
            app.step(conn, app.lookup(conn, rid))
    frames = app.read(rid)["frames"]
    assert len(frames) == 24 and frames[10]["description"] == "Clear"
    assert len(app.read(other)["frames"]) == 1
    dt = app.datetime.fromisoformat
    result = app.search(
        rid, "truck", dt(frames[18]["capturedAt"]), dt(frames[20]["capturedAt"]), -1, 50
    )
    assert [r["tick"] for r in result["items"]] == [18, 19]
    assert app.evidence(rid, 1)["trigger"]["capturedAt"].endswith("00:00:03+00:00")
    with pytest.raises(app.HTTPException):
        app.control(rid, app.Control(action="pause"))


def test_restart(db):
    rid = app.create(app.Run())["id"]
    app.setup()
    assert app.read(rid)["status"] == "paused"
    app.control(rid, app.Control(action="resume"))
    assert app.read(rid)["status"] == "running"


def test_capacity(db):
    for _ in range(10):
        app.create(app.Run())
    with pytest.raises(app.HTTPException) as exc:
        app.create(app.Run())
    assert exc.value.status_code == 429
