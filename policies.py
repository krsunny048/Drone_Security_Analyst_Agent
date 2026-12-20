from analyst import sample, SCENARIOS, reduce_frame, parse
from datetime import datetime
from pydantic import BaseModel, Field, model_validator
from typing import Literal

SCENARIOS.update(
    normal="Routine daylight",
    repeat="Repeat sightings",
    return_trip="Vehicle re-entry",
    after="After-hours access",
    dwell="Extended gate stay",
    restricted="Restricted entry",
    battery="Battery emergency",
    missing="Telemetry gap",
    outage="Link loss",
    combined="Combined emergency",
    custom="Custom observations",
)
ZONES = [
    "Main gate",
    "Launch pad",
    "North lot",
    "Restricted zone",
    "Garage",
    "Warehouse",
]


class Observation(BaseModel):
    description: str = Field(max_length=200)
    location: Literal[
        "Main gate", "Launch pad", "North lot", "Restricted zone", "Garage", "Warehouse"
    ]
    altitudeM: float = Field(default=12, ge=0, le=500)
    battery: int = Field(default=80, ge=0, le=100)
    connection: Literal["Online", "Lost", "Missing"] = "Online"

    @model_validator(mode="after")
    def valid(self):
        if parse(self.description)[1] == "unknown":
            raise ValueError(
                "Use Clear or ID [attributes] person/car/truck enters/present/exits"
            )
        return self


class Policy(BaseModel):
    low: int = Field(20, ge=2, le=90)
    critical: int = Field(10, ge=1, le=89)
    timeout: int = Field(2, ge=1, le=30)
    ceiling: int = Field(30, ge=5, le=500)
    cooldown: int = Field(3, ge=0, le=120)
    occupancy: int = Field(3, ge=1, le=30)
    afterHours: bool = False
    repeatVisits: bool = False

    @model_validator(mode="after")
    def check(self):
        if self.low <= self.critical:
            raise ValueError("Low must exceed critical")
        return self


def observe(name, t, custom):
    f = sample("day" if name in ("normal", "day", "repeat", "return_trip") else name, t)
    f.update(
        battery=96 - t,
        heading=(40 + t * 7) % 360,
        speed=round(2 + t % 5 * 0.4, 1),
        gps="3D fix",
        connection="Online",
        flight="Patrol",
        drone="D01",
        simulated=True,
    )
    if name in ("night", "brief", "day"):
        return f
    f.update(description="Clear", location="Main gate", altitudeM=12)
    if name == "custom":
        f.update(custom[t])
    if name == "normal" and t < 8:
        f.update(location="Garage", description="C2 white car present")
    if name == "repeat":
        f.update(location="Warehouse", description="T1 blue truck present")
    if name == "return_trip":
        f["description"] = (
            sample("day", t)["description"].split(" | ")[0]
            if t < 4 or 18 <= t <= 22
            else "Clear"
        )
    if name in ("after", "dwell", "combined") and t < (3 if name == "after" else 12):
        f["description"] = "P1 person present"
    if name in ("restricted", "combined") and 12 <= t < 18:
        f.update(
            location="Restricted zone",
            description="P2 person enters" if t == 12 else "P2 person present",
        )
    if name in ("battery", "combined"):
        f["battery"] = max(5, 24 - t)
    if name == "missing" and 4 <= t <= 10:
        f["connection"] = "Missing"
    if name == "outage" and 3 <= t < 8:
        f["connection"] = "Lost"
    if f["connection"] == "Missing":
        f.update(
            altitudeM=None,
            battery=None,
            speed=None,
            gps=None,
            heading=None,
            flight=None,
        )
    return f


def process(state, f, dwell, policy):
    t = f["tick"]
    if t != state.get("cursor", -1) + 1 or f["capturedAt"] <= state.get("lastTime", ""):
        raise ValueError("Duplicate or out-of-order observation")
    state.update(cursor=t, lastTime=f["capturedAt"])
    original = state["alerts"]
    state["alerts"] = [a for a in original if not a.get("extra")]
    before = len(state["alerts"])
    reduce_frame(state, f, dwell)
    for a in state["alerts"][before:]:
        a.update(
            id=len(original) + 1,
            status="Open",
            category="Safety" if a["rule"] == "Pad clearance" else "Security",
        )
        original.append(a)
    state["alerts"] = original
    current = set()
    events = f["events"] = []

    def flag(rule, severity, why, track="D01", category="Safety", start=None):
        key = rule + track
        current.add(key)
        previous = next((a for a in reversed(original) if a.get("extra") == key), None)
        if previous and (
            previous["endTick"] is None
            or f.get("seconds", t) - state["seconds"][str(previous["endTick"])]
            < policy["cooldown"]
        ):
            return
        original.append(
            dict(
                id=len(original) + 1,
                rule=rule,
                trackId=track,
                severity=severity,
                reason=why,
                extra=key,
                status="Open",
                startTick=t if start is None else start,
                triggerTick=t,
                endTick=None,
                category=category,
                recommendation=(
                    "Review zone footage and check access authorization."
                    if category == "Security"
                    else "Notify the flight operator and verify "
                    + rule.lower()
                    + " against the flight log."
                ),
            )
        )

    b = f.get("battery")
    if b is not None and b < policy["critical"]:
        flag(
            "Critical battery", "Critical", f"Battery {b}% below {policy['critical']}%."
        )
    elif b is not None and b < policy["low"]:
        flag("Low battery", "High", f"Battery {b}% below {policy['low']}%.")
    if f["connection"] == "Missing":
        since = state.setdefault("gap", t)
        elapsed = f.get("seconds", t) - state["seconds"][str(since)]
        if elapsed >= policy["timeout"]:
            flag(
                "Missing telemetry",
                "High",
                f"No update for {elapsed:.1f}s.",
                start=since,
            )
    else:
        state.pop("gap", None)
    if f["connection"] == "Lost":
        flag("Connection loss", "Critical", "Drone link reported lost.")
    if (f.get("altitudeM") or 0) > policy["ceiling"]:
        flag("Altitude deviation", "High", f"Above {policy['ceiling']} m ceiling.")
    n = 0
    for o in f["objects"]:
        k = o["trackId"]
        if o["action"] == "exits":
            events.append(k + " exit")
            continue
        n += 1
        if state["visits"][k][-1] == t:
            events.append(k + (" entry" if o["action"] == "enters" else " first seen"))
        if "sourceFrame" in f:
            seen = state.setdefault("videoSeen", {})
            prior = seen.get(k)
            if not prior or prior["tick"] != t - 1 or prior["kind"] != o["kind"]:
                seen[k] = dict(first=t, second=f["seconds"], kind=o["kind"])
            item = seen[k]
            item["tick"] = t
            elapsed = f["seconds"] - item["second"]
            if elapsed >= 5 and not item.get("reported"):
                events.append(
                    f"{k} {o['kind']} visible continuously for {elapsed:.1f}s"
                )
                item["reported"] = True
            if o["kind"] == "person" and elapsed >= 10:
                flag(
                    "Sustained visibility",
                    "Informational",
                    f"{k} visible for {elapsed:.1f}s. Review footage for context. Movement or intent cannot be inferred from duration.",
                    k,
                    "Security",
                    item["first"],
                )
        if f["location"] == "Restricted zone":
            flag(
                "Restricted entry",
                "High",
                k + " observed inside restricted zone.",
                k,
                "Security",
            )
        if policy["repeatVisits"] and len(state["visits"][k]) > 1:
            flag(
                "Repeat visit",
                "Low",
                k + " observed on another visit.",
                k,
                "Security",
                state["visits"][k][0],
            )
        if (
            "sourceFrame" not in f
            and policy["afterHours"]
            and (datetime.fromisoformat(f["capturedAt"]).hour not in range(6, 22))
        ):
            flag(
                "After-hours activity",
                "Informational",
                k + " present outside day shift.",
                k,
                "Security",
            )
    if n > policy["occupancy"]:
        flag(
            "Zone occupancy", "Medium", f"{n} tracks exceed limit.", "zone", "Security"
        )
    for a in original:
        if a.get("extra") and a["extra"] not in current and a["endTick"] is None:
            a.update(endTick=t, endReason="Condition ended")
        if a["triggerTick"] == t:
            events.append(a["rule"])
    return f
