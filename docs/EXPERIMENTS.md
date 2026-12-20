# Reproducible trials

Use Experimentation Lab or python lab.py. The saved run in experiments/baseline.json is a local observation. Durations vary by machine. The UI uses actual API results and persists the last ten runs per session.

| Trial | Hypothesis and method | Outcome and interpretation |
|---|---|---|
| 1 Memory | Count observations independently and then by visit on Midnight patrol | 22 observations, four tracks, five visits. A repeated vehicle creates a new visit after exit |
| 2 Threshold | Label 15, 45, 61, 90 and 130 second stays independently using a 60-second policy | 30 seconds produced one false positive. 60 matched all five labels. 120 missed two positives. A chosen reference threshold is not proof of field accuracy |
| 3 Deduplication | Count qualifying ticks versus one alert per continuous stay at 60 seconds | 104 flags become three episodes. Aggregation removes 101 repeated flags |
| 4 Sampling | Probe four intervals at 1, 5 and 10 Hz over 30 seconds | Three, one and zero intervals missed. Designed intervals illustrate aliasing, not camera accuracy |
| 5 Search | Fifteen repetitions per method on an in-memory truck query, every tenth row a match | At 10,000 rows median scan, indexed SQL and FTS5 took 0.636, 0.467 and 0.382 ms in the saved run. All matched the expected set. No network included |
| 6 Tracking | Verify model wiring before claiming tracking results | ByteTrack integrated with YOLOX. Blank clip and positive still smoke tests passed. A two-tracker comparison requires labeled sequences and a second validated tracker, so no comparative score is reported |
| 7 Scale | Increase indexed samples from 100 to 1,000 and 10,000 | Search samples and write throughput in JSON. Combined in-memory database reached 596 KiB. Excludes images, disk, wall pacing and concurrent traffic |
| 8 Failure | Run test_extended.py for duplicate and out-of-order data, telemetry loss, malformed uploads, empty results, API failure and isolation | Passed locally. JUnit results in experiments/tests.xml. External API timeout is simulated |

