import asyncio, base64, csv, io
import json
import os
import sqlite3
import time
import uuid
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator
from policies import observe, process, Observation, Policy, ZONES
from contextvars import ContextVar
from fastapi import Request, UploadFile, Form
from fastapi.responses import StreamingResponse, JSONResponse
from pathlib import Path
import re, logging, collections

owner = ContextVar("owner", default="local")

from analyst import SCENARIOS, initial, reduce_frame, sample

DB = os.getenv("SENTINEL_DB", "sentinel.sqlite")
LENGTH = 24
VIDEO_LIMIT = 150_000_000


@contextmanager
def database(write=False):
    db = sqlite3.connect(DB, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        db.execute("pragma foreign_keys=on")
        db.execute("begin immediate" if write else "begin")
        yield db
        db.commit()
    finally:
        db.close()


def setup():
    with database(True) as db:
        db.executescript("""
        pragma journal_mode=WAL;
        create table if not exists runs(
          id text primary key, scenario text, dwell integer, status text,
          tick integer, state text, updated real);
        create table if not exists frames(
          run text references runs on delete cascade, tick integer,
          captured text, data text, primary key(run,tick));
        create table if not exists previews(
          run text references runs on delete cascade, tick integer,
          jpeg blob, primary key(run,tick));
        create index if not exists by_time on frames(run,captured);
        create table if not exists objects(
          run text, tick integer, track text, kind text, primary key(run,tick,track),
          foreign key(run,tick) references frames on delete cascade);
        create index if not exists by_kind on objects(run,kind,tick);
        create virtual table if not exists words using fts5(run unindexed,tick unindexed,description);
        create trigger if not exists remove_text after delete on runs begin delete from words where run=old.id; end;
        create table if not exists messages(run text references runs on delete cascade,question text,answer text);
        create table if not exists experiments(owner text,result text);
        create table if not exists settings(owner text primary key,config text);
        update runs set status='paused' where status='running';
        update runs set status='failed',state=json_set(state,'$.error','Video interrupted. Upload again.') where status='processing';
        """)


def lookup(db, rid):
    row = db.execute("select * from runs where id=?", (rid,)).fetchone()
    if row is None or json.loads(row["state"]).get("owner", "local") != owner.get():
        raise HTTPException(404, "Run expired or missing")
    return row


def step(db, row):
    tick = row["tick"] + 1
    state = json.loads(row["state"])
    frame = observe(row["scenario"], tick, state.get("custom", []))
    persist(db, row, state, frame)


def persist(db, row, state, frame):
    tick = frame["tick"]
    if frame.get("image"):
        db.execute(
            "insert into previews values(?,?,?)",
            (row["id"], tick, base64.b64decode(frame["image"])),
        )
        frame["image"] = f"/api/v1/runs/{row['id']}/preview/{tick}"
    process(state, frame, row["dwell"], state.get("policy", Policy().model_dump()))
    db.execute(
        "insert into words values(?,?,?)", (row["id"], tick, frame["description"])
    )
    db.execute(
        "insert into frames values(?,?,?,?)",
        (row["id"], tick, frame["capturedAt"], json.dumps(frame)),
    )
    db.executemany(
        "insert into objects values(?,?,?,?)",
        [(row["id"], tick, o["trackId"], o["kind"]) for o in frame["objects"]],
    )
    db.execute(
        "update runs set tick=?,state=?,status=?,updated=? where id=?",
        (
            tick,
            json.dumps(state),
            "completed" if tick == state.get("length", LENGTH) - 1 else row["status"],
            time.time(),
            row["id"],
        ),
    )


def advance():
    with database(True) as db:
        db.execute("delete from runs where updated<?", (time.time() - 86400,))
        db.execute(
            "delete from experiments where json_extract(result,'$.created')<?",
            (time.time() - 86400,),
        )
        for row in db.execute(
            "select * from runs where status='running' and updated<=?",
            (time.time() - 0.12,),
        ).fetchall():
            if time.time() - row["updated"] >= 1 / json.loads(row["state"]).get(
                "speed", 1
            ):
                db.execute("savepoint observation")
                try:
                    step(db, row)
                except (ValueError, KeyError, IndexError):
                    db.execute("rollback to observation")
                    db.execute(
                        "update runs set status='failed',state=json_set(state,'$.error','Invalid observation') where id=?",
                        (row["id"],),
                    )
                db.execute("release observation")


@asynccontextmanager
async def lifespan(_):
    setup()

    async def clock():
        while True:
            await asyncio.sleep(0.125)
            try:
                await asyncio.to_thread(advance)
            except sqlite3.Error:
                logging.exception("Scheduler storage failure")

    task = asyncio.create_task(clock())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(title="Sentinel AI", lifespan=lifespan)
api = APIRouter(prefix="/api/v1")


class Run(BaseModel):
    scenarioId: str = "night"
    policy: Policy = Policy()
    custom: list[Observation] = Field(default_factory=list, max_length=180)
    speed: Literal[1, 2, 4, 8] = 1

    @model_validator(mode="after")
    def validate_run(self):
        if self.scenarioId not in SCENARIOS or (self.scenarioId == "custom") != bool(
            self.custom
        ):
            raise ValueError("Unknown scenario or invalid custom observations")
        return self

    dwellSeconds: int = Field(default=5, ge=1, le=120)


class Control(BaseModel):
    action: Literal["pause", "resume"]


@api.get("/health")
def health():
    with database() as db:
        db.execute("select id from runs limit 1")
    return {"status": "ready"}


@api.get("/scenarios")
def scenarios():
    return [dict(id=k, title=v, durationSeconds=LENGTH) for k, v in SCENARIOS.items()]


def snapshot(db, rid):
    row = lookup(db, rid)
    state = json.loads(row["state"])
    frames = [
        json.loads(f[0])
        for f in db.execute("select data from frames where run=? order by tick", (rid,))
    ]
    return dict(
        id=rid,
        scenarioId=row["scenario"],
        status=row["status"],
        dwellSeconds=row["dwell"],
        frames=frames,
        duration=state.get("length", LENGTH),
        policy=state.get("policy", {}),
        created=state.get("created"),
        speed=state.get("speed", 1),
        custom=state.get("custom", []),
        progress=state.get("progress"),
        error=state.get("error"),
        visits=state["visits"],
        counts=state["counts"],
        alerts=state["alerts"],
    )


def capacity(db):
    if (
        db.execute("select count(*) from runs where status='running'").fetchone()[0]
        >= 10
    ):
        raise HTTPException(429, "Patrol capacity reached. Retry in 25 seconds.")


@api.post("/runs", status_code=201)
def create(config: Run):
    with database(True) as db:
        capacity(db)
        rid = uuid.uuid4().hex
        state = dict(
            initial(),
            owner=owner.get(),
            created=time.time(),
            length=len(config.custom) or LENGTH,
            policy=config.policy.model_dump(),
            custom=config.model_dump()["custom"],
            speed=config.speed,
        )
        if config.scenarioId == "after":
            state["policy"]["afterHours"] = True
        if config.scenarioId == "return_trip":
            state["policy"]["repeatVisits"] = True
        db.execute(
            "insert into runs values(?,?,?,'running',-1,?,?)",
            (
                rid,
                config.scenarioId,
                config.dwellSeconds,
                json.dumps(state),
                time.time(),
            ),
        )
        step(db, lookup(db, rid))
        return snapshot(db, rid)


@api.get("/runs/{rid}")
def read(rid: str):
    with database() as db:
        return snapshot(db, rid)


@api.post("/runs/{rid}/control")
def control(rid: str, body: Control):
    with database(True) as db:
        row = lookup(db, rid)
        if row["status"] not in ("running", "paused"):
            raise HTTPException(409, "Patrol completed")
        status = "paused" if body.action == "pause" else "running"
        if status != row["status"]:
            if status == "running":
                capacity(db)
            db.execute(
                "update runs set status=?,updated=? where id=?",
                (status, time.time(), rid),
            )
        return snapshot(db, rid)


@api.get("/runs/{rid}/frames")
def search(
    rid: str,
    object: str | None = None,
    start: datetime | None = Query(None, alias="from"),
    to: datetime | None = None,
    afterTick: int = -1,
    limit: int = Query(50, ge=1, le=100),
    keyword: str = "",
    zone: str = "",
    track: str = "",
    event: str = "",
    severity: str = "",
    order: Literal["asc", "desc"] = "asc",
    offset: int = 0,
):
    with database() as db:
        lookup(db, rid)
        sql = "select data from frames f where run=? and tick>?"
        args = [rid, afterTick]
        for op, value in [(">=", start), ("<", to)]:
            if value:
                if not value.tzinfo:
                    raise HTTPException(422, "Include timezone")
                sql += " and captured " + op + " ?"
                args.append(value.astimezone(timezone.utc).isoformat())
        if object:
            sql += " and exists(select 1 from objects o where o.run=f.run and o.tick=f.tick and kind=?)"
            args.append(object.lower())
        if keyword:
            tokens = re.findall(r"\w+", keyword)[:8]
            if not tokens:
                return dict(items=[], nextAfterTick=None)
            sql += " and tick in(select tick from words where run=? and words match ?)"
            args.extend([rid, " AND ".join('"' + word + '"*' for word in tokens)])
        for field, val in [("location", zone), ("events", event)]:
            if val:
                sql += " and json_extract(data,'$." + field + "') like ?"
                args.append("%" + val + "%")
        if track:
            sql += " and exists(select 1 from objects where run=f.run and tick=f.tick and track=?)"
            args.append(track.upper())
        if severity:
            sql += " and tick in(select json_extract(value,'$.triggerTick') from json_each(?,'$.alerts') where json_extract(value,'$.severity')=?)"
            args.extend([lookup(db, rid)["state"], severity])
        rows = [
            json.loads(r[0])
            for r in db.execute(
                sql + " order by tick " + order + " limit ? offset ?",
                args + [limit + 1, max(0, offset)],
            )
        ]
        return dict(
            items=rows[:limit],
            nextAfterTick=rows[limit - 1]["tick"] if len(rows) > limit else None,
        )


@api.get("/runs/{rid}/frames/{tick}")
def detail(rid: str, tick: int):
    data = read(rid)
    if not 0 <= tick < len(data["frames"]):
        raise HTTPException(404, "Frame missing")
    return data["frames"][tick]


@api.get("/runs/{rid}/alerts/{aid}")
def evidence(rid: str, aid: int):
    data = read(rid)
    for a in data["alerts"]:
        if a["id"] == aid:
            return dict(
                alert=a,
                start=data["frames"][a["startTick"]],
                trigger=data["frames"][a["triggerTick"]],
            )
    raise HTTPException(404, "Alert missing")


from intelligence import history, answer, paraphrase
import aerial
import vision, tempfile, threading
from fastapi import BackgroundTasks
from pydantic import TypeAdapter, ValidationError
from starlette.responses import Response

requests = collections.defaultdict(collections.deque)


@app.middleware("http")
async def session(request: Request, call_next):
    sid = request.cookies.get("sentinel", "")
    if not re.fullmatch("[a-f0-9]{32}", sid):
        sid = uuid.uuid4().hex
    owner.set(sid)
    if request.url.path.startswith("/api/"):
        if len(requests) > 512:
            requests.pop(next(iter(requests)))
        if (
            request.method != "GET"
            and request.headers.get("sec-fetch-site") == "cross-site"
        ):
            return Response(status_code=403)
        if (
            request.url.path == "/api/v1/video"
            and int(request.headers.get("content-length") or 0)
            > VIDEO_LIMIT + 1_000_000
        ):
            return JSONResponse({"detail": "Maximum video file size 150 MB"}, 413)
        if (
            request.url.path != "/api/v1/video"
            and int(request.headers.get("content-length") or 0) > 26_000_000
        ):
            return JSONResponse({"detail": "Maximum request size 26 MB"}, 413)
        preview_request = request.method == "GET" and "/preview/" in request.url.path
        q = requests[(sid, "previews" if preview_request else "api")]
        now = time.monotonic()
        while q and q[0] < now - 60:
            q.popleft()
        if len(q) >= 300:
            return JSONResponse({"detail": "Slow down and retry shortly"}, 429)
        q.append(now)
        logging.getLogger("uvicorn.error").info(
            json.dumps({"method": request.method, "path": request.url.path})
        )
    response = await call_next(request)
    if request.cookies.get("sentinel") != sid:
        response.set_cookie(
            "sentinel",
            sid,
            httponly=True,
            samesite="strict",
            max_age=86400,
            secure=request.url.scheme == "https",
        )
    return response


@api.get("/settings")
def settings():
    with database() as db:
        val = db.execute(
            "select config from settings where owner=?", (owner.get(),)
        ).fetchone()
    return dict(
        policy=json.loads(val[0]) if val else Policy().model_dump(),
        video=vision.available(),
        videoLimit=VIDEO_LIMIT,
        aerialModel=vision.aerial_available(),
        demos=aerial.catalog(),
        aerialResults=(
            json.loads(Path("experiments/aerial.json").read_text())
            if Path("experiments/aerial.json").is_file()
            else []
        ),
        gemini=bool(os.getenv("GEMINI_API_KEY")),
        zones=ZONES,
        database="SQLite + FTS5",
        semantic=False,
    )


@api.put("/settings")
def configure(policy: Policy):
    with database(True) as db:
        db.execute(
            "insert or replace into settings values(?,?)",
            (owner.get(), policy.model_dump_json()),
        )
    return policy


@api.get("/runs")
def missions():
    with database() as db:
        return [
            dict(x)
            for x in db.execute(
                """select id,scenario,status,tick+1 frames,dwell,
            json_extract(state,'$.progress.demo') demo,
            json_extract(state,'$.created') created,json_array_length(state,'$.alerts') alerts
            from runs where json_extract(state,'$.owner')=? order by created desc""",
                (owner.get(),),
            )
        ]


@api.delete("/runs/{rid}")
def remove(rid: str):
    with database(True) as db:
        lookup(db, rid)
        db.execute("delete from runs where id=?", (rid,))
    return {"deleted": rid}


@api.get("/runs/{rid}/stream")
async def stream(rid: str):
    with database() as db:
        lookup(db, rid)

    async def changes():
        last = None
        while True:
            with database() as db:
                try:
                    row = lookup(db, rid)
                except HTTPException:
                    return
            if last != row["updated"]:
                last = row["updated"]
                yield "data: " + str(row["tick"]) + "\n\n"
            if row["status"] not in ("running", "processing"):
                return
            await asyncio.sleep(0.4)

    return StreamingResponse(
        changes(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@api.get("/runs/{rid}/telemetry")
def telemetry(rid: str):
    return [
        {k: v for k, v in f.items() if k not in ("objects", "image", "description")}
        for f in read(rid)["frames"]
    ]


@api.get("/runs/{rid}/objects")
def tracks(rid: str):
    return history(read(rid))


@api.get("/runs/{rid}/events")
def events(rid: str):
    return [
        dict(tick=f["tick"], event=e) for f in read(rid)["frames"] for e in f["events"]
    ]


@api.get("/runs/{rid}/alerts")
def alerts(rid: str):
    return read(rid)["alerts"]


@api.post("/runs/{rid}/alerts/{aid}/{action}")
def modify(rid: str, aid: int, action: Literal["acknowledge", "resolve"]):
    with database(True) as db:
        state = json.loads(lookup(db, rid)["state"])
        if not 1 <= aid <= len(state["alerts"]):
            raise HTTPException(404, "Unknown incident")
        a = state["alerts"][aid - 1]
        if a["status"] == "Resolved" and action == "acknowledge":
            raise HTTPException(409, "Already resolved")
        a["status"] = "Acknowledged" if action == "acknowledge" else "Resolved"
        db.execute("update runs set state=? where id=?", (json.dumps(state), rid))
        return snapshot(db, rid)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400)
    enhance: bool = False


@api.get("/runs/{rid}/summary")
def summary(rid: str):
    return answer(read(rid), "summary")


@api.get("/runs/{rid}/chat")
def chat(rid: str):
    with database() as db:
        lookup(db, rid)
        return [
            dict(question=q, **json.loads(a))
            for q, a in db.execute(
                "select question,answer from messages where run=? order by rowid",
                (rid,),
            )
        ]


@api.delete("/runs/{rid}/chat")
def clear_chat(rid: str):
    with database(True) as db:
        lookup(db, rid)
        db.execute("delete from messages where run=?", (rid,))
    return []


@api.post("/runs/{rid}/chat")
def ask(rid: str, body: Question):
    with database() as db:
        data = snapshot(db, rid)
        counts = dict(
            db.execute(
                "select kind,count(*) from objects where run=? group by kind", (rid,)
            )
        )
        prev = db.execute(
            "select answer from messages where run=? order by rowid desc limit 1",
            (rid,),
        ).fetchone()
    result = answer(data, body.question, json.loads(prev[0]) if prev else None, counts)
    if body.enhance:
        result = paraphrase(result)
    with database(True) as db:
        lookup(db, rid)
        db.execute(
            "insert into messages values(?,?,?)",
            (rid, body.question, json.dumps(result)),
        )
    return dict(question=body.question, **result)


class Reading(BaseModel):
    seconds: float = Field(ge=0, le=120)
    location: Literal[
        "Main gate", "Launch pad", "Restricted zone", "Garage", "Warehouse", "North lot"
    ]
    altitudeM: float = Field(ge=0, le=1000)
    battery: int = Field(ge=0, le=100)


def infer(rid, file, iterator, sid, temporary=True):
    owner.set(sid)
    try:
        for f in iterator:
            with database(True) as db:
                row = lookup(db, rid)
                state = json.loads(row["state"])
                persist(db, row, state, f)
        with database(True) as db:
            db.execute("update runs set status='completed' where id=?", (rid,))
    except Exception:
        logging.exception("video failed")
        with database(True) as db:
            db.execute(
                "update runs set status='failed',state=json_set(state,'$.error','Video processing failed') where id=?",
                (rid,),
            )
    finally:
        iterator.close()
        vision.lock.release()
        if temporary:
            Path(file).unlink(missing_ok=True)


@api.post("/video", status_code=202)
def upload(
    file: UploadFile,
    tasks: BackgroundTasks,
    fps: int = Form(1, ge=1, le=10),
    confidence: float = Form(0.35, ge=0.15, le=0.95),
    readings: str = Form("[]"),
    model: Literal["yolox", "visdrone"] = Form("yolox"),
    tiles: int = Form(1, ge=1, le=2),
):
    if not vision.available() or (
        model == "visdrone" and not vision.aerial_available()
    ):
        raise HTTPException(503, "Video analysis disabled on this host")
    if Path(file.filename or "").suffix.lower() not in (".mp4", ".avi", ".mov"):
        raise HTTPException(422, "Use MP4, MOV or AVI")
    if (file.size or 0) > VIDEO_LIMIT:
        raise HTTPException(413, "Maximum video file size 150 MB")
    try:
        items = TypeAdapter(list[Reading]).validate_json(readings)
        if any(a.seconds >= b.seconds for a, b in zip(items, items[1:])):
            raise ValueError
    except ValueError:
        raise HTTPException(
            422,
            "Provide ordered readings with seconds, location, battery and altitudeM",
        )
    if not vision.lock.acquire(False):
        raise HTTPException(429, "Video worker busy")
    path = None
    try:
        with tempfile.NamedTemporaryFile(
            suffix=Path(file.filename).suffix, delete=False
        ) as temp:
            path = temp.name
            while chunk := file.file.read(1024 * 1024):
                if temp.tell() + len(chunk) > VIDEO_LIMIT:
                    raise HTTPException(413, "Maximum video file size 150 MB")
                temp.write(chunk)
        iterator = vision.samples(
            path, fps, confidence, [i.model_dump() for i in items], model, tiles
        )
        return queue_video(path, iterator, tasks, True)
    except Exception as exc:
        vision.lock.release()
        if path:
            Path(path).unlink(missing_ok=True)
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(422, "Could not decode video. Check format and duration.")


def queue_video(path, iterator, tasks, temporary):
    meta = next(iterator)
    rid = uuid.uuid4().hex
    state = dict(
        initial(),
        owner=owner.get(),
        created=time.time(),
        progress=meta,
        length=meta["expected"],
        policy=settings()["policy"],
    )
    with database(True) as db:
        db.execute(
            "insert into runs values(?, 'video',5,'processing',-1,?,?)",
            (rid, json.dumps(state), time.time()),
        )
    tasks.add_task(infer, rid, path, iterator, owner.get(), temporary)
    return read(rid)


@api.get("/runs/{rid}/telemetry.csv")
def telemetry_export(rid: str):
    data = read(rid)
    fields = [
        "source",
        "frame",
        "seconds",
        "location",
        "altitudeM",
        "speed",
        "heading",
        "battery",
        "connection",
    ]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for f in data["frames"]:
        writer.writerow(
            dict(
                source="SIMULATED" if f.get("simulated") else "USER_PROVIDED",
                frame=f.get("sourceFrame", f["tick"]),
                seconds=f.get("seconds", f["tick"]),
                **{key: f.get(key) for key in fields[3:]},
            )
        )
    return Response(
        output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=telemetry-{rid}.csv"},
    )


@api.get("/runs/{rid}/preview/{tick}")
def frame_image(rid: str, tick: int):
    with database() as db:
        lookup(db, rid)
        row = db.execute(
            "select jpeg from previews where run=? and tick=?", (rid, tick)
        ).fetchone()
        if not row:
            raise HTTPException(404, "No preview")
        return Response(
            row[0],
            media_type="image/jpeg",
            headers={"Cache-Control": "private, max-age=300", "Vary": "Cookie"},
        )


@api.get("/demos/{key}/preview")
def preview(key: Literal["traffic", "walkway", "parking"]):
    thumb = aerial.clip(key).with_suffix(".jpg")
    if not vision.available() or not thumb.is_file():
        raise HTTPException(404, "No local thumbnail")
    return Response(thumb.read_bytes(), media_type="image/jpeg")


class DemoConfig(BaseModel):
    model: Literal["yolox", "visdrone"] = "yolox"
    fps: int = Field(2, ge=1, le=5)
    confidence: float = Field(0.20, ge=0.15, le=0.95)
    tiles: int = Field(2, ge=1, le=2)


@api.post("/demos/{key}", status_code=202)
def demo(
    key: Literal["traffic", "walkway", "parking"],
    body: DemoConfig,
    tasks: BackgroundTasks,
):
    if not vision.available() or (
        body.model == "visdrone" and not vision.aerial_available()
    ):
        raise HTTPException(503, "Detector unavailable on this host")
    if not aerial.clip(key).is_file() or not aerial.csv_path(key).is_file():
        raise HTTPException(404, "Local research clip unavailable")
    if not vision.lock.acquire(False):
        raise HTTPException(429, "Video worker busy")
    try:
        path = str(aerial.clip(key))
        iterator = vision.samples(
            path,
            body.fps,
            body.confidence,
            aerial.readings(key),
            body.model,
            body.tiles,
            key,
        )
        return queue_video(path, iterator, tasks, False)
    except Exception:
        vision.lock.release()
        raise HTTPException(422, "Could not load selected research clip")


import lab


@api.post("/experiments")
def execute(cfg: lab.Config):
    result = lab.run(cfg)
    with database(True) as db:
        db.execute(
            "insert into experiments values(?,?)", (owner.get(), json.dumps(result))
        )
        db.execute(
            "delete from experiments where owner=? and rowid not in(select rowid from experiments where owner=? order by rowid desc limit 10)",
            (owner.get(), owner.get()),
        )
    return result


@api.get("/experiments")
def results():
    with database() as db:
        return [
            json.loads(r[0])
            for r in db.execute(
                "select result from experiments where owner=? order by rowid desc",
                (owner.get(),),
            )
        ]


@api.post("/runs/{rid}/replay", status_code=201)
def replay(rid: str):
    data = read(rid)
    if data["scenarioId"] == "video":
        raise HTTPException(409, "Use indexed playback for video")
    return create(
        Run(
            scenarioId=data["scenarioId"],
            dwellSeconds=data["dwellSeconds"],
            custom=data["custom"],
            policy=data["policy"],
            speed=data["speed"],
        )
    )


@api.get("/runs/{rid}/report")
def incident_report(rid: str):
    data = read(rid)
    return dict(
        summary=answer(data, "summary"),
        incidents=[
            dict(
                **a,
                observedAt=data["frames"][a["triggerTick"]]["capturedAt"],
                observation=data["frames"][a["triggerTick"]]["description"],
            )
            for a in data["alerts"]
        ],
    )


app.include_router(api)
app.mount("/", StaticFiles(directory="dist", html=True, check_dir=False))
