# HTTP API

Use /api/v1 with the same browser session. Open /docs for executable examples. Exceptions return detail. Resource IDs from another session return 404.

| Route | Behavior |
|---|---|
| GET /health, /scenarios, /settings | Storage readiness, simulation list and mode availability |
| PUT /settings | Validate a policy for subsequent missions |
| GET or POST /runs | Session history or creation with scenarioId, speed, dwellSeconds, custom and policy |
| GET or DELETE /runs/{id} | Current snapshot including status, frames and incidents, or deletion |
| POST /runs/{id}/control or /replay | Pause/resume via action or clone simulation |
| GET /runs/{id}/stream | SSE tick notifications |
| POST /video | Multipart file, fps, confidence and optional readings JSON string. 202 for accepted work |
| GET /runs/{id}/frames | object, keyword, zone, track, event, severity, from inclusive, to exclusive, order, offset and limit. Include timezone in API times |
| GET /runs/{id}/frames/{tick} | One zero-based sample. UI labels start at one |
| GET /runs/{id}/telemetry, /objects, /events or /alerts | Mission-scoped histories |
| GET /runs/{id}/alerts/{aid} | Start and trigger evidence |
| POST /runs/{id}/alerts/{aid}/acknowledge or /resolve | Update operator status |
| GET /runs/{id}/summary or /report | Evidence-linked summary or structured incident report |
| GET, POST or DELETE /runs/{id}/chat | Read, ask with question and enhance, or clear |
| GET or POST /experiments | List previous measurements or run a bounded comparison |

Server API key values never go to clients. The optional draft feature is opt-in. Without a configured key answers stay local.

## Aerial missions

GET /api/v1/settings includes local demo availability, detector capability and saved benchmark rows. POST /api/v1/demos/{key} accepts traffic, walkway or parking. The JSON configuration specifies model (visdrone or yolox), fps (1–5), confidence and tiles (1 or 2). HTTP 202 returns a run ID. Poll the run or use its SSE stream. Progress metadata identifies the model and source count. Frames contain sourceFrame, seconds, normalized xyxy boxes, trackId, confidence and telemetrySource. User uploads accept model and tiles as additional form fields.

GET /api/v1/runs/{id}/preview/{tick} retrieves a session-scoped JPEG. GET /api/v1/runs/{id}/telemetry.csv exports per-sample readings including provenance. Monitor timestamps for video are elapsed times. Wall-clock timestamps in storage use ingest start plus elapsed time, so nighttime rules are disabled for uploaded footage without a known capture clock.
