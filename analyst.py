"""Original synthetic patrol inputs and deterministic observation reducer."""

import re
from datetime import datetime, timedelta, timezone

SCENARIOS = {"night": "Midnight patrol", "day": "Day shift", "brief": "Brief encounter"}
GATE, PAD, LOT = "Main gate", "Launch pad", "North lot"


def sample(scenario, tick):
    start = datetime(2026, 6, 12, 23, 59, 54, tzinfo=timezone.utc)
    if scenario == "day":
        start = start.replace(hour=11)
    location = GATE if tick < 11 else PAD if tick < 17 else LOT
    altitude = 3 if 13 <= tick <= 15 else 4 if location == PAD else 12
    clauses = []
    if tick <= 3 or 18 <= tick <= 22:
        action = (
            "enters" if tick in (0, 18) else "exits" if tick in (3, 22) else "present"
        )
        clauses.append("T1 blue Ford F150 truck " + action)
    if 4 <= tick <= (6 if scenario == "brief" else 9):
        clauses.append("P1 person present")
    if 12 <= tick <= 15 and scenario != "brief":
        clauses.append("P2 person present")
    if 19 <= tick <= 21:
        clauses.append("C1 white car present")
    return dict(
        tick=tick,
        capturedAt=(start + timedelta(seconds=tick)).isoformat(),
        location=location,
        altitudeM=altitude,
        description=" | ".join(clauses) or "Clear",
    )


def parse(text):
    objects = {}
    unknown = False
    if text.strip().lower() != "clear":
        for clause in text.split("|"):
            match = re.fullmatch(
                r"(\w+) (.*?)(truck|person|car) (enters|present|exits)",
                clause.strip(),
                re.I,
            )
            if not match or (match[2] and not match[2].endswith(" ")):
                unknown = True
                continue
            track, attributes, kind, action = match.groups()
            track = track.upper()
            if track in objects:
                raise ValueError("Duplicate track")
            objects[track] = dict(
                trackId=track,
                attributes=attributes.strip(),
                kind=kind.lower(),
                action=action.lower(),
            )
    return list(objects.values()), "unknown" if unknown else "parsed"


def initial():
    return dict(active={}, visits={}, counts={}, alerts=[], timers={})


def reduce_frame(state, frame, dwell):
    t = frame["tick"]
    objects, status = (
        (frame["objects"], "inferred")
        if "objects" in frame
        else parse(frame["description"])
    )
    frame.update(objects=objects, parseStatus=status)
    hour = datetime.fromisoformat(frame["capturedAt"]).hour
    timers = {}
    state.setdefault("seconds", {})[str(t)] = frame.get("seconds", t)
    for obj in objects:
        track, kind = obj["trackId"], obj["kind"]
        state["counts"][kind] = state["counts"].get(kind, 0) + 1
        if obj["action"] == "exits":
            state["active"].pop(track, None)
            continue
        last = state["active"].get(track)
        if last is None or (obj["action"] == "enters" and last < t - 1):
            state["visits"].setdefault(track, []).append(t)
        state["active"][track] = t
        if kind != "person":
            continue
        if frame["location"] == GATE and "sourceFrame" not in frame and (hour >= 22 or hour < 6):
            rule, delay = "Gate loitering", dwell
            reason = f"{track} remained at the main gate for {dwell}s after hours."
            advice = "Review the gate camera and confirm access with security."
        elif (
            frame["location"] == PAD
            and frame["altitudeM"] is not None
            and frame["altitudeM"] < 4
        ):
            rule, delay = "Pad clearance", 0
            reason = f"{track} on the launch pad at {frame['altitudeM']} m drone altitude, below 4 m."
            advice = "Ask the operator to verify pad clearance before descent."
        else:
            continue
        key = rule + track
        since = timers[key] = state["timers"].get(key, t)
        prior = next(
            (a for a in reversed(state["alerts"]) if a["rule"] + a["trackId"] == key),
            None,
        )
        elapsed = frame.get("seconds", t) - state["seconds"][str(since)]
        if elapsed >= delay and (
            not prior
            or (
                prior["endTick"] is not None
                and frame.get("seconds", t) - state["seconds"][str(prior["endTick"])]
                >= state.get("policy", {}).get("cooldown", 0)
            )
        ):
            state["alerts"].append(
                dict(
                    id=len(state["alerts"]) + 1,
                    rule=rule,
                    severity="High" if delay == 0 else "Medium",
                    trackId=track,
                    startTick=since,
                    triggerTick=t,
                    endTick=None,
                    reason=reason,
                    recommendation=advice,
                )
            )
    for alert in state["alerts"]:
        if alert["endTick"] is None and alert["rule"] + alert["trackId"] not in timers:
            alert["endTick"] = t
            alert["endReason"] = (
                "Evidence interrupted"
                if not any(o["trackId"] == alert["trackId"] for o in objects)
                else "Condition ended"
            )
    state["timers"] = timers
    return frame
