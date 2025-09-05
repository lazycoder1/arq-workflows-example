from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Optional

from fastapi import FastAPI, HTTPException

from arq import create_pool
from app.config import get_redis_settings, get_delay_seconds


@dataclass
class AppState:
    redis_pool: Any | None = None


state = AppState()
app = FastAPI(title="ARQ Workflow API")


@app.on_event("startup")
async def on_startup() -> None:
    state.redis_pool = await create_pool(get_redis_settings())


@app.on_event("shutdown")
async def on_shutdown() -> None:
    if state.redis_pool:
        await state.redis_pool.close()


@app.post("/start-workflow")
async def start_workflow(payload: dict[str, Any]) -> dict[str, Any]:
    workflow_id: Optional[str] = payload.get("workflow_id")
    user_id: Optional[str] = payload.get("user_id")
    email: Optional[str] = payload.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="email is required")
    if not workflow_id:
        if user_id:
            workflow_id = f"wf_{user_id}"
        else:
            workflow_id = "wf_demo"

    if not state.redis_pool:
        raise HTTPException(status_code=503, detail="Worker pool not ready")

    delay_seconds = get_delay_seconds()
    await state.redis_pool.enqueue_job("run_workflow", workflow_id, email, delay_seconds)

    return {"workflow_id": workflow_id, "status": "started", "message": "Workflow initiated successfully"}


@app.get("/workflow/{workflow_id}/status")
async def workflow_status(workflow_id: str) -> dict[str, Any]:
    # Use the ARQ redis client directly
    if not state.redis_pool:
        raise HTTPException(status_code=503, detail="Worker pool not ready")

    client = state.redis_pool
    status_key = f"wf:{workflow_id}:status"
    log_key = f"wf:{workflow_id}:log"
    completed_key = f"wf:{workflow_id}:completed_at"

    status = await client.get(status_key)
    if status is None:
        raise HTTPException(status_code=404, detail="workflow not found")

    logs = await client.lrange(log_key, 0, -1)
    logs_str = [l.decode() if isinstance(l, (bytes, bytearray)) else str(l) for l in logs]
    completed_at = await client.get(completed_key)
    if isinstance(completed_at, (bytes, bytearray)):
        completed_at = completed_at.decode()

    return {
        "workflow_id": workflow_id,
        "status": status.decode() if isinstance(status, (bytes, bytearray)) else str(status),
        "logs": logs_str,
        "completed_at": completed_at,
    }


