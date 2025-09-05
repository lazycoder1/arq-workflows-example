from __future__ import annotations

import asyncio
from typing import Any, Dict, List
from datetime import datetime, timezone


async def say_hello(ctx: dict[str, Any], name: str) -> str:
    await asyncio.sleep(0.1)
    return f"Hello, {name}!"


async def process_numbers(ctx: dict[str, Any], numbers: List[int]) -> Dict[str, Any]:
    await asyncio.sleep(0.1)
    total = sum(numbers)
    squares = [n * n for n in numbers]
    return {"total": total, "squares": squares, "count": len(numbers)}


# --- Multi-step example jobs ---
async def step_one(ctx: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    await asyncio.sleep(0.1)
    payload = dict(payload)
    payload["step_one"] = "validated"
    return payload


async def step_two(ctx: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    await asyncio.sleep(0.1)
    payload = dict(payload)
    # pretend to enrich with extra data
    payload["step_two"] = {"enriched": True, "meta": {"source": "arq"}}
    return payload


async def step_three(ctx: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    await asyncio.sleep(0.1)
    payload = dict(payload)
    # final transformation/aggregation
    payload["step_three"] = "completed"
    return payload


# --- Workflow demo job and helpers ---
async def run_workflow(
    ctx: dict[str, Any],
    workflow_id: str,
    email: str,
    delay_seconds: float = 120.0,
) -> str:
    """Runs a 3-step workflow with logging to Redis.

    Stores status under keys:
    - wf:{workflow_id}:status -> one of started|running|completed
    - wf:{workflow_id}:log -> list of messages
    - wf:{workflow_id}:completed_at -> RFC3339 timestamp
    """
    redis = ctx["redis"]

    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    status_key = f"wf:{workflow_id}:status"
    log_key = f"wf:{workflow_id}:log"
    completed_key = f"wf:{workflow_id}:completed_at"

    await redis.set(status_key, "started")
    await redis.rpush(log_key, f"[Step 1] Sending welcome email to {email}")
    await asyncio.sleep(0.1)
    await redis.rpush(log_key, "[Step 1] Welcome email sent successfully")

    await redis.set(status_key, "running")
    await redis.rpush(log_key, f"[Step 2] Starting {int(delay_seconds)}-second delay")
    await asyncio.sleep(delay_seconds)
    await redis.rpush(log_key, "[Step 2] Delay completed, proceeding to next task")

    await redis.rpush(log_key, f"[Step 3] Sending follow-up message to {email}")
    await asyncio.sleep(0.1)
    await redis.rpush(log_key, "[Step 3] Follow-up message sent successfully")

    await redis.set(status_key, "completed")
    await redis.set(completed_key, now_iso())
    await redis.rpush(
        log_key,
        f"[Workflow] All tasks completed for workflow {workflow_id}",
    )
    return workflow_id


