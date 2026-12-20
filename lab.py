import time, sqlite3, statistics, tracemalloc
from analyst import initial, reduce_frame
from policies import observe, process, Policy
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field
from typing import Literal


class Config(BaseModel):
    scenario: Literal[
        "night",
        "day",
        "brief",
        "combined",
        "restricted",
        "missing",
        "battery",
        "return_trip",
        "outage",
        "repeat",
        "dwell",
        "normal",
        "after",
    ] = "night"
    dwell: int = Field(5, ge=1, le=120)
    cooldown: int = Field(3, ge=0, le=60)
    fps: Literal[1, 5, 10] = 5
    stateful: bool = True
    method: Literal["Scan", "SQL", "FTS5"] = "SQL"


def scores(tp, fp, fn):
    return dict(
        tp=tp,
        fp=fp,
        fn=fn,
        precision=round(tp / (tp + fp), 3) if tp + fp else None,
        recall=round(tp / (tp + fn), 3) if tp + fn else None,
    )


def timed(fn):
    t = time.perf_counter()
    res = fn()
    return res, round((time.perf_counter() - t) * 1000, 3)


def run(cfg):
    state = initial()
    frames = [observe(cfg.scenario, t, []) for t in range(24)]
    pol = Policy(
        cooldown=cfg.cooldown,
        afterHours=cfg.scenario == "after",
        repeatVisits=cfg.scenario == "return_trip",
    ).model_dump()
    _, ms = timed(lambda: [process(state, f, cfg.dwell, pol) for f in frames])
    raw = sum(len(f["objects"]) for f in frames)
    visits = sum(map(len, state["visits"].values()))
    totals = {
        "night": 5,
        "day": 5,
        "brief": 4,
        "normal": 1,
        "repeat": 1,
        "return_trip": 2,
        "dwell": 1,
        "after": 1,
        "restricted": 1,
        "combined": 2,
        "battery": 0,
        "missing": 0,
        "outage": 0,
    }
    expected = totals[cfg.scenario]
    benchmark = []
    for limit in sorted({30, 60, 120, cfg.dwell}):
        tp = fp = fn = flags = episodes = 0
        for duration, positive in [
            (15, False),
            (45, False),
            (61, True),
            (90, True),
            (130, True),
        ]:
            test = initial()
            for i in range(duration + 1):
                f = observe("dwell", 0, [])
                f.update(
                    tick=i,
                    capturedAt=(
                        datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=i)
                    ).isoformat(),
                )
                reduce_frame(test, f, limit)
                flags += bool(test["alerts"])
            matched = bool(test["alerts"])
            episodes += matched
            tp += matched and positive
            fp += matched and not positive
            fn += not matched and positive
        benchmark.append(
            dict(
                seconds=limit,
                flags=flags,
                episodes=episodes,
                duplicates=flags - episodes,
                **scores(tp, fp, fn)
            )
        )
    sampling = []
    for fps in (1, 5, 10):

        def probe():
            found = set()
            for i in range(0, 300, 10 // fps):
                for j, (a, b) in enumerate([(3, 4), (13, 15), (80, 110), (184, 185)]):
                    if a <= i < b:
                        found.add(j)
            return len(found)

        n, elapsed = timed(probe)
        sampling.append(dict(fps=fps, samples=30 * fps, missed=4 - n, ms=elapsed))
    db = sqlite3.connect(":memory:")
    db.executescript(
        "create table frames(t integer,kind text);create index bykind on frames(kind);create virtual table words using fts5(kind);"
    )
    sizes = []
    prev = 0
    for count in (100, 1000, 10000):
        rows = [(t, "truck" if t % 10 == 0 else "person") for t in range(prev, count)]

        def insert():
            db.executemany("insert into frames values(?,?)", rows)
            db.executemany("insert into words(rowid,kind) values(?,?)", rows)
            db.commit()

        _, elapsed = timed(insert)
        for method, sql in [
            ("Scan", "select t from frames not indexed where kind='truck'"),
            ("SQL", "select t from frames where kind='truck'"),
            ("FTS5", "select rowid from words where words match 'truck'"),
        ]:

            def lookup():
                return set(r[0] for r in db.execute(sql))

            hits = lookup()
            sizes.append(
                dict(
                    rows=count,
                    method=method,
                    ms=round(statistics.median(timed(lookup)[1] for _ in range(15)), 3),
                    kb=db.execute("pragma page_count").fetchone()[0]
                    * db.execute("pragma page_size").fetchone()[0]
                    // 1024,
                    writesPerSec=round(len(rows) * 1000 / max(elapsed, 0.001)),
                    exact=hits == set(range(0, count, 10)),
                )
            )
        prev = count
    db.close()
    return dict(
        config=cfg.model_dump(),
        created=time.time(),
        latencyMs=ms,
        framesPerSec=round(24000 / max(ms, 0.001)),
        observations=raw,
        distinct=len(state["visits"]),
        visits=visits,
        expected=expected,
        alerts=len(state["alerts"]),
        thresholds=benchmark,
        sampling=sampling,
        search=sizes,
    )


if __name__ == "__main__":
    import json

    print(json.dumps(run(Config()), indent=2))
