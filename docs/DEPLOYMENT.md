# Local release and deployment

Only local packages are authorized. No cloud resources or accounts were used. Keep the simulation accessible without evaluator credentials.

## Single service

Extract Sentinel-Deploy.zip. Docker Compose uses one Python service, a named SQLite volume and a health check. Run docker compose up --build and visit http://localhost:8080. Alternatively install requirements.txt with Python 3.12 and run python -m uvicorn app:app --port 8080. The included dist directory is built ahead of time. One origin avoids cross-site cookies, CORS and two separate releases.

For a future Docker host use the archive root as build context. Route HTTPS to PORT, falling back to 8080. Set one replica and one ASGI worker. Attach a writable volume at /data owned by the container user. Check /api/v1/health. Configure gateway size and rate limits, turn off proxy buffering for SSE, and test cold starts. Never enable local inference on an unrestricted public service. The image omits the model, optional video libraries, private materials and credentials. No secret is required. The container was not built locally because Docker is unavailable.

## Optional Vercel frontend

The separate frontend archive requires a Python host. Replace the HTTPS destination in vercel.config.example.json with its actual base URL, retaining /api/:path*, then rename to vercel.json and use the extracted root as static output. The proxy must preserve cookies and SSE. Prefer the single-origin service if the proxy buffers streams. The archive by itself cannot run FastAPI. No live host was selected or verified.

## Acceptance

Test a clean browser, launch a patrol, reload, search, inspect evidence, ask an unsupported question, run a lab comparison, and repeat with a second browser to verify separation. The portal expects a live app link, a short report shared via Drive and one recording narrated by the candidate. Keep the app running through review.
