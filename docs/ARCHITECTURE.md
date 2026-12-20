# Sentinel AI 2.0 | Implemented architecture

~~~mermaid
flowchart LR
 S[Scripted or custom frames] --> P[Observation parser]
 V[Local video] --> Y[OpenCV and YOLOX]
 Y --> B[ByteTrack]
 B --> R[Mission reducer]
 P --> R
 T[Timed telemetry] --> R
 R --> D[(SQLite and FTS5)]
 D --> A[FastAPI and SSE]
 D --> Q[Evidence retrieval]
 Q --> A
 A --> U[React console]
~~~

A single scheduler advances simulation ticks. State and evidence commit atomically per observation. Wall-time pacing is separate from the scenario clock. A background video job uses one process-local lock. Simulation avoids loading the vision libraries. Source frames and indexed samples have separate identifiers. A video job stores compressed sample previews with the observations and deletes its temporary upload.

The reducer checks sequence and timestamps, retrieves visits and open rules, updates per-ID presence, evaluates security and safety policies, records evidence and recommends human review. Open, acknowledged and resolved are operator states. A separate end tick records the end of a condition. Explicit exits and returns determine re-entry. Missing detections interrupt continuous dwell. Gaps are reported separately from exits.

Tables are runs with session owner, policy, cursor and bounded JSON state, frames keyed by mission and tick, objects keyed by mission, tick and track, words for FTS5, messages, settings and experiments. Queries combine indexes with filters. SSE signals changes and HTTP reads a snapshot. The UI polls for recovery. A restart pauses simulations and marks interrupted video jobs failed.

The same-origin application uses a random HTTP-only session cookie. Source records expire after a day of inactivity. API details are generated at /docs. This session model is for bounded demos. See LIMITATIONS.md.
