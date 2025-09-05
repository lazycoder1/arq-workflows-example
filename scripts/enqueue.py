from __future__ import annotations

import argparse
import asyncio
from typing import List

from arq import create_pool

from app.config import get_redis_settings


async def main() -> None:
    parser = argparse.ArgumentParser(description="Enqueue example ARQ jobs")
    parser.add_argument("--name", required=True, help="Name for the greeting job")
    parser.add_argument(
        "--numbers",
        nargs="*",
        type=int,
        default=[1, 2, 3],
        help="Numbers for processing job",
    )
    parser.add_argument(
        "--run-multistep",
        action="store_true",
        help="Run a chained multi-step workflow (step_one -> step_two -> step_three)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="Seconds to wait for job results",
    )
    args = parser.parse_args()

    redis_settings = get_redis_settings()
    redis_pool = await create_pool(redis_settings)

    greeting_job = await redis_pool.enqueue_job("say_hello", args.name)
    numbers_job = await redis_pool.enqueue_job("process_numbers", args.numbers)

    greeting = await greeting_job.result(timeout=args.timeout)
    numbers_result = await numbers_job.result(timeout=args.timeout)

    print("say_hello:", greeting)
    print("process_numbers:", numbers_result)

    if args.run_multistep:
        initial_payload = {"user": args.name, "numbers": args.numbers}
        step1 = await (await redis_pool.enqueue_job("step_one", initial_payload)).result(
            timeout=args.timeout
        )
        step2 = await (await redis_pool.enqueue_job("step_two", step1)).result(
            timeout=args.timeout
        )
        step3 = await (await redis_pool.enqueue_job("step_three", step2)).result(
            timeout=args.timeout
        )
        print("multi_step_result:", step3)


if __name__ == "__main__":
    asyncio.run(main())


