# Expanded scope | Verification matrix

The original F01–F13 and bonus rows remain in FEATURE_SPEC.md. This matrix tracks the expanded 36-section brief.

| Sections | Implementation | Evidence or gap |
|---|---|---|
| 1–5 | Architecture review, React, FastAPI, SQLite and deterministic reducer | PLAN, DECISIONS and implementation modules |
| 6–7 | Thirteen built-in patrols plus custom input, optional video and synchronized telemetry | Scenario tests, real ONNX smoke checks. Named zones only |
| 8–10 | Visit memory, dwell, restricted area, battery, link, altitude, evidence and incident lifecycle | test_patrol.py and test_extended.py. No physical action |
| 11–12 | Structured frame search, FTS5, session filtering and paging | Local search comparison. Optional CLIP/FAISS disabled |
| 13 | Supported intent retrieval with evidence, conversation persistence and optional Gemini draft | Unsupported-question and failure tests. No live model API verification |
| 14–23 | Eight responsive workspaces with real mission state | smoke.mjs, screenshots. No free-form map editor |
| 24 | FastAPI operations and SSE | /docs, /openapi.json and API.md |
| 25–26 | Experiments, independent labels, failure and browser tests | experiments directory. No BoT-SORT trial |
| 27–29 | Size caps, one video job, local session separation and upload-ready packages | No Docker daemon or public hosting verification |
| 30–31 | Design, decisions, debugging notes and scale proposal | docs directory |
| 32–33 | Editable report, PDF, seven-minute capture sequence and speaking cues | Candidate narration pending |
| 34–36 | Simulation-first delivery and local validation | Public deployment and external submission excluded by user |
