## ARQ + Redis Workflow Example (uv-based)

This repository showcases a small, end-to-end background workflow system built with **ARQ** (async Python task queue) and **Redis**, exposed via a **FastAPI** API and managed with **uv**. It includes a worker that runs both single- and multi-step jobs, an endpoint to start a demo workflow, and a status endpoint that reads live progress and logs from Redis. Use Docker (or docker-compose) to run Redis locally and try the flow in minutes.

### Prerequisites

- **Python** >= 3.10
- **uv** (package/dependency manager). Install from the official docs: [Install uv](`https://docs.astral.sh/uv/getting-started/installation/`).
- **Docker** (for running Redis locally)

### Setup

1) Create and use a local virtual environment (recommended):

```bash
uv venv .venv
source .venv/bin/activate
```

2) Install project dependencies:

```bash
uv sync
```

3) Configure environment variables:

- Copy `env.example` (non-dot, checked in) to `.env` and adjust as needed. If your tooling hides dotfiles creation, you can also export the variables in your shell.
  - You can provide either a single `REDIS_URL` or separate host/port/db/password variables.

```bash
cp env.example .env
```

### Run Redis locally with Docker

You have two options:

- Use Docker directly:

```bash
docker run -d --name arq-redis -p 6379:6379 redis:7-alpine
```

- Or use the provided `docker-compose.yml`:

```bash
docker compose up -d
```

Once running, verify Redis is reachable (optional):

```bash
docker exec -it arq-redis redis-cli ping
# Expect: PONG
```

### Environment variables

Set in `.env` (or environment) — if `REDIS_URL` is set it takes precedence over the other fields.

- `REDIS_URL` (example: `redis://localhost:6379/0`)
- `REDIS_HOST` (default: `localhost`)
- `REDIS_PORT` (default: `6379`)
- `REDIS_DB` (default: `0`)
- `REDIS_PASSWORD` (default: empty)

### Start the ARQ worker

Run the worker using ARQ's CLI, pointing at the `WorkerSettings` class:

```bash
uv run arq app.worker_settings.WorkerSettings
```

Keep this running in a terminal – it will listen for jobs.

### Start the API (FastAPI)

In another terminal:

```bash
uv run uvicorn app.api:app --reload --port 8000
```

Start a workflow:

```bash
curl -X POST "http://localhost:8000/start-workflow" \
     -H "Content-Type: application/json" \
     -d '{"user_id": "demo123", "email": "test@example.com"}'
```

Check status:

```bash
curl "http://localhost:8000/workflow/wf_demo123/status"
```

Note: The delay duration is controlled by `WORKFLOW_DELAY_SECONDS` (default 120 seconds).

### Enqueue and test jobs

With the worker running, in a second terminal, enqueue example jobs:

```bash
uv run python -m scripts.enqueue --name "Ada" --numbers 1 2 3 4
```

Expected output includes the results of `say_hello` and `process_numbers` jobs.

To run the multi-step workflow demo (three chained ARQ functions):

```bash
uv run python -m scripts.enqueue --name "Ada" --numbers 1 2 3 4 --run-multistep
```

This enqueues and awaits `step_one`, `step_two`, and `step_three` in sequence, printing the final payload.

### Project structure

```text
app/
  __init__.py
  config.py           # Loads env and builds Redis settings for ARQ
  jobs.py             # Example ARQ jobs
  worker_settings.py  # ARQ WorkerSettings definition
scripts/
  enqueue.py          # Enqueues example jobs and awaits results
```

### Troubleshooting

- Ensure Redis is running and network-accessible at the configured host/port.
- If the worker isn’t picking up jobs, verify the worker process is running and `REDIS_URL`/host/port are correct.
- If you change `.env`, restart any running worker processes.


