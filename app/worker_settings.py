from __future__ import annotations

from app.config import get_redis_settings
from app.jobs import process_numbers, say_hello, step_one, step_two, step_three, run_workflow


class WorkerSettings:
    # ARQ discovers these attributes via the CLI import
    redis_settings = get_redis_settings()
    functions = [say_hello, process_numbers, step_one, step_two, step_three, run_workflow]


