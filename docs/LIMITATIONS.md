# Operating limits

The simulation uses controlled English, explicit zones and synthetic IDs. Map positions are illustrative, not measured ground coordinates. The simulated drone and objects update at sample times. There is no live drone connection, biometric identification, arbitrary telemetry stream or physical intervention.

The CPU video path supports YOLOX Tiny and VisDrone-trained YOLO11n with ByteTrack. See [measured limitations](AERIAL_BENCHMARK.md). Micro F1 was substantially better for vehicles with the aerial model, but neither detector reliably localized pedestrians. Inferred IDs may switch or fragment. Temporal activity is measured as continuous visibility, not stationary behavior. Zone occupancy is a configurable demonstration rule over visible tracks and may flag false positives. CSV readings are simulated for bundled footage. Public distribution of the noncommercial clips is outside the release scope. No second tracker or vector index was evaluated.

The local analyst recognizes a bounded set of intents and can retrieve preceding frames relative to the previous answer. It does not support arbitrary dialogue. Unrecognized wording may fail or match a broad intent. Optional Gemini drafts are separately labeled and require explicit opt-in and server configuration. Never use a draft as the source of a decision. The live external API was not called.

This is a local prototype. Cookie scoping, small upload limits and per-session throttling are insufficient for hostile public traffic. Apply a gateway, identities, authorization, private media storage and sandboxed decoders before exposing video upload. Simulation, snapshots and SSE assume one worker. No production SLA is implied.
