# Sentinel AI | Feature spec

A property owner can see what happened during a drone patrol, decide which alerts need attention and retrieve the frames behind a decision without replaying the whole patrol.

1. Pair every simulated text frame with drone telemetry and log people, vehicles and activity with time and location.
2. Detect security and safety conditions as observations arrive. Explain each alert with evidence and a suggested human response.
3. Search the complete patrol by time or object, including quiet frames in time searches.

## Requirements traceability matrix

Source F is FlytBase Agentic AI Assignment (1).pdf, pages 1–4. Page numbers below refer to that private brief. U denotes the user's instructions. Milestones point to PLAN.md. See RESULTS.md for completed checks and remaining work. Examples in the PDF illustrate behavior and do not prescribe a vehicle, model or threshold.

### Required assignment work

| ID | Page | Obligation | Deliverable and acceptance evidence |
|---|---|---|---|
| F01 | 1,2 | Working fixed-property drone analyst with simulated text frames and telemetry processed together as they arrive | M1–M3 replay time, location and altitude with each description in order |
| F02 | 1,2 | Identify objects and activity, retain context and produce contextual logs | M2 truck and person logs include attributes, place and time. Recognize a return across the patrol |
| F03 | 1,2 | Immediate rule-based security and safety alerts | M2 gate dwell and low-altitude hazard trigger on first qualifying frame without repeated alerts |
| F04 | 1,2 | Timestamped frame-by-frame index searchable by time or object | M1 and M3 verify empty frames, time boundaries, truck results and evidence links |
| F05 | 2 | Short owner-value spec with two or three key requirements | Opening section above, include in M5 report |
| F06 | 2 | Simple AI-assisted architecture covering ingestion, storage and alerts | ARCHITECTURE.md and M5 diagram |
| F07 | 1,2 | Direct AI tools across stages, explore indexing, generate at least one prototype component and assist testing | M0–M5 preserve prompt, generated rule component, human review, corrections and AI-assisted tests |
| F08 | 2 | Behavioral test cases | M2–M4 run fixtures below and show actual outcomes |
| F09 | 1,3 | Submit three links through emailed portal within two days of receipt, anyone with link can view | M6 record receipt deadline and verify all three signed out before submission |
| F10 | 3 | Live interactive deployed app available through review | M4 and M6 exercise public URL, keep hosting active. Repository URL insufficient |
| F11 | 3 | Short PDF or Google Doc report shared through Drive | M5–M6 check readable Drive link |
| F12 | 3 | One 5–8 minute screen recording in candidate's own voice, shared by link | M5–M6 check runtime, audible narration and playback. Missing voiceover means rejection |
| F13 | 4 | Arrange own environment, tools and dataset. Original work required | M1 author synthetic patrols. M5 document provenance and personal decisions. Plagiarism disqualifies |

### Optional features and guidance

| ID | Page | Item | Proposed treatment and check |
|---|---|---|---|
| B1 | 2 | Polished navigable dashboard | Prioritize M3. Inspect logs, alerts and frame search on one screen |
| B2 | 2 | One-sentence AI video summary | Stretch only. Verify learned model output against full patrol facts if added. Baseline template recap earns no assumed AI credit |
| B3 | 2 | Follow-up questions | M3 if time. Answer supported object and visit questions from stored facts with frame references. Explain unsupported requests |
| G1 | 3 | Flexible report topics | M5 cover approach and diagram, assumptions, dataset, models, tool/config choices, dynamic and emergency tests, results and recommendations, concrete AI contributions, learning/new tools and next steps |
| G2 | 3 | Suggested 80% demo and 20% process | M5 timing and content in PLAN.md |
| G3 | 1,2,4 | Language, tools and dataset discretionary. Code sharing unnecessary | Python and original text fixtures. No repository deliverable |

### Evaluation evidence

| Pages | Weight | Criterion | Evidence for reviewer |
|---|---:|---|---|
| 2 | 25% | Correctness and model performance | Parsed descriptions, expected versus actual alerts, relevant recommendations and errors |
| 2 | 25% | Reasoning and scalability | Whole-run visit memory, evidence drill-down, measured replay load and scaling limits |
| 3 | 30% | Experimentation and innovation | Compare frame-only and memory-based decisions on identical inputs. Show changed threshold and explain failures |
| 3 | 20% | Documentation and process | Clear design, short report and narrated demonstration of actual AI workflow |

### User constraints and planning deliverables

| ID | Requirement | Verification |
|---|---|---|
| U1 | Simulation first, no paid APIs, GPU or reviewer credentials | M4 offline CPU smoke test and signed-out hosted test |
| U2 | 48-hour scope, simple stack, independently testable stages | PLAN.md and DECISIONS.md |
| U3 | Extract mandatory and optional items and map coverage | F, B, G and rubric tables above |
| U4 | Compare three architectures, accuracy, cost, scale and latency | DECISIONS.md |
| U5 | Design schema, API, workflow and risk controls | ARCHITECTURE.md |
| U6 | Five planning files and approval before implementation | M0 and AGENTS.md |
| U7 | Optional semantic search and conditional LangGraph | Deferred in DECISIONS.md |

## Proposed acceptance fixtures

Times are UTC. Tests own the expected labels. Each frame represents one second.

| Input | Expected behavior |
|---|---|
| Quiet frame, then unrecognized wording | Both retrievable by time. Unknown wording flagged, never treated as confirmed quiet |
| Blue Ford F150 truck T1 at gate for three frames, explicit exit, same T1 enters later | Two visits, all matching frames indexed, no double count from persistence. A different ID stays separate |
| Person P1 at main gate from 23:59:58 through 00:00:03 | One after-hours alert at 00:00:03 with start and trigger frames. Recommend gate camera review |
| Same trace ending at five elapsed seconds with threshold changed to six | No dwell alert. Daytime and interrupted presence also negative |
| Person at launch pad, drone at 4 m then 3 m then 3 m | One simulated safety alert below 4 m. Recommend operator review of pad clearance |
| Malformed pair, duplicate tick, two objects, overlapping search filters | Reject invalid pair, ignore duplicate, retain both objects, return each matching frame once |


## Expanded release

See REQUIREMENTS_MATRIX.md for the expanded scope. The original table above describes the initial proposal. The deployed-link gate remains outside local delivery.
