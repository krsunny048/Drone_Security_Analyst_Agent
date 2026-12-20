# Sentinel AI | Seven-minute narration

Run Record.cmd with Python 3.12 installed. Open http://127.0.0.1:8091 in desktop Chrome, select Walkthrough-visuals.mp4 and click Record with microphone. Keep the tab visible. The notes below advance with the screen captures. Adapt the words to your own experience, speak throughout and review your downloaded WebM. Alternatively, use these cues for one live screen recording. Never submit the silent rehearsal alone.

## 0:00–0:20 | Mission Control
A property owner wants to know which vehicles returned and when an operator should intervene. Open Midnight patrol. Each second, a text frame arrives with the drone's simulated telemetry. The schematic follows the camera zone. Every frame is retained, even if nothing happens.

## 0:20–0:35 | Gate alert
Watch the main gate. P1 appeared at 23:59:58. At three seconds past midnight, five seconds have elapsed, so the gate rule opens a single incident. The operator can inspect the supporting observations.

## 0:35–0:55 | Safety
At the launch pad a second person appears. At four metres the rule stays quiet. At three metres the system asks an operator to verify clearance. The recommendation combines the observation with altitude. The application never controls the drone.

## 0:55–1:15 | Missions
Open Missions. The scenario selector includes emergencies, normal patrols and custom observations. Local installations also accept video. OpenCV samples frames, YOLOX detects objects and ByteTrack associates tracks. The demonstration here uses the simulation. Uploaded video and simulation are labeled separately.

## 1:15–1:36 | Frame Explorer
Open Frame Explorer and filter by truck. Nine frames match. Switch to Grid and compare timestamps. A truck can appear repeatedly while remaining on the property, so counting sightings as visits would inflate the number of entries.

## 1:36–1:57 | Object Intelligence
The object table lists first and last observations, observed duration and explicit exits. T1 entered twice, once near the gate and once in the north lot. We can associate the visits because this simulation supplies an ID. In real video the tracker can lose identity.

## 1:57–2:20 | Incident Center
Open the gate decision trace. The first sample is frame five and the trigger is frame ten. Six observations span five elapsed seconds. Click Evidence 10 to inspect the original text and telemetry. The alert is about a rule condition. It makes no claim about the person's intentions.

## 2:20–2:38 | Acknowledgement
Close the frame inspector and acknowledge the incident. This records operator review while preserving the original evidence. The observation can end independently of the operator's decision to resolve the case. The incident history keeps both facts visible.

## 2:38–3:00 | AI Analyst
Ask whether any vehicle returned. The analyst retrieves T1 and its two entries. The numbered timestamps link to the evidence. Common questions work locally, including when Gemini is unavailable. This is a bounded question interface, so it cannot infer a person's identity or intent.

## 3:00–3:22 | Follow-up
Ask what to review first. The higher-severity pad alert is prioritized. Now ask what happened before this incident. The analyst uses the prior answer's evidence anchor to retrieve the preceding frames. That lets the reviewer verify which observations were available at the time.

## 3:22–3:38 | Counterfactual replay
Replay the same mission at six seconds using eight-times playback. The gate incident disappears. The pad incident remains. A stricter policy would miss the original qualifying event. A smaller alert count alone does not imply better performance.

## 3:38–4:02 | Experimentation Lab
Run the comparison. There are 22 sightings, four IDs and five visits. The threshold table uses five separate synthetic stays. With the benchmark labels fixed at sixty seconds, thirty seconds introduces one false positive. A threshold of one hundred and twenty seconds misses two episodes.

## 4:02–4:20 | Sampling and search
Four scripted intervals illustrate how a slow sampler misses short events. Compare the SQL, scan and full-text timings. They measure local database queries. They exclude network, decoding and model inference.

## 4:20–4:45 | Combined emergency
Choose Combined emergency in Missions and replay. The restricted-zone entry and battery warnings arise from independent conditions. The critical battery threshold is lower than the warning threshold. Repeated low readings should not create a new incident on every tick. These thresholds are configurable demonstration values.

## 4:45–5:05 | System Settings
Open System Settings. Show the enabled processing modes, database, property zones, and policy thresholds. The simulation runs without a subscription or GPU. Local video inference is optional. The public deployment bundle deliberately disables expensive video processing.

## 5:05–5:36 | Scaling
One scheduler and SQLite keep the prototype simple. For a thousand drones I would partition events by drone, batch inference separately from rule evaluation and store evidence in object storage. A slow feed must not block other properties. I would track queue lag, lost frames and time from trigger to notification, then test failure recovery under realistic concurrency.

## 5:36–6:04 | First prompt
Describe what you personally did before prompting. The first planning request asked Codex to inspect the assignment, compare three approaches and prioritize a working simulation. Explain why you wanted the architecture reviewed first. The full assignment allowed text descriptions, and every frame had to be searchable, including frames with no detections.

## 6:04–6:32 | Development process
Explain how you expanded the brief from a single screen to eight workspaces. Codex generated the implementation, tests and report draft. One failed test was particularly useful. The expected count confused unique IDs with visits. Checking the truck's entry and exit history explained why four tracks produced five visits. The revised test checks both quantities.

## 6:32–7:00 | Evidence and next step
Describe a test you actually reviewed. The automated checks cover interrupted observations, corrupted uploads, mission isolation and unsupported questions. The browser exercises the full investigation flow. A real model ran locally on test inputs. The main remaining research question is how well tracking survives occlusion in labeled aerial footage. Finish before the visual track ends.

## Delivery checklist
Review audio levels, sharing permissions and duration. The candidate supplies personal narration and decides what to submit. The assignment calls for three reviewable links. This delivery is local only.
