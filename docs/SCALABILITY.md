# Design for 1,000 feeds

At five sampled frames per second, 1,000 drones generate 5,000 samples per second. This is a design target, not a measured capacity. Separate asynchronous ingest from decoding and inference. Partition a durable queue by property and drone. Retain source sequence numbers, watermarks and idempotency keys. Late samples enter a correction stream. Prioritize telemetry and alerts over preview refreshes under backpressure.

Batch independent frames by model and resolution on GPU workers. Keep per-track association and stateful decisions ordered on their drone partition. Checkpoint reducer state and offsets together. Replay from a durable log after worker failure. Emit notifications via a transactional outbox, with delivery receipts, retries and dead-letter review.

Replace single-writer SQLite with partitioned PostgreSQL. Put video and evidence in encrypted object storage with per-property access policies and lifecycle deletion. Use a vector index only after measured demand for semantic retrieval. Push deltas to stateless SSE gateways. Measure queue age, P95 ingest-to-alert time, track fragmentation, false positives, GPU utilization, storage cost and missing telemetry. Control cost with adaptive sampling, batched inference and shorter routine retention. Preserve evidence windows and policy-critical samples when reducing load.
