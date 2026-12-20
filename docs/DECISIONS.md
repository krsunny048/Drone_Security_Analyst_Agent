# Decision record

Three alternatives were reviewed. A browser-only simulation minimizes hosting cost and local latency but pauses with browser lifecycle and fragments history. The selected React and FastAPI design uses a single CPU process, explicit state transitions and SQLite. It is reproducible for controlled text and scales to bounded demonstrations. A mandatory video and LLM stack would add decode, inference and network latency, external service costs, uncertain tracking accuracy and concurrency requirements.

The expanded release retains the chosen baseline and adds optional local inference. OpenCV DNN runs YOLOX Tiny ONNX without a GPU or runtime weight download. ByteTrack associates detections. The small model trades fine-object recall for modest resource needs. The local path is separately enabled from the CPU simulation deployment image.

SSE tick notifications plus occasional snapshot recovery replace the earlier polling-only approach. SQLite FTS5 now supports keyword queries. An explicit reducer avoids graph infrastructure for one ordered observe-and-act loop. SQL and rule outputs remain authoritative even when optional Gemini drafts are requested. No vector index is needed for the controlled vocabulary. The UI uses Inter, Lucide, custom CSS and SVG, with Vite as build tool.

The repository keeps the original flat entry points so Windows startup and existing tests still work. Separate Python modules cover ingestion, policies, model inference, retrieval and benchmarks. The main React module orchestrates the pages and Map.tsx renders the property. Split large components as ownership grows. One-origin packaging is preferred for cookie and SSE behavior. A split frontend archive is also available.
