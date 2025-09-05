from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv
from arq.connections import RedisSettings


# Load environment variables from a local .env file if present
load_dotenv()


def get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    return os.getenv(name, default)


def get_redis_settings() -> RedisSettings:
    """Build RedisSettings from env.

    Precedence: REDIS_URL > (REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD)
    """
    redis_url = get_env("REDIS_URL")
    if redis_url:
        return RedisSettings.from_dsn(redis_url)

    host = get_env("REDIS_HOST", "localhost")
    port_raw = get_env("REDIS_PORT", "6379")
    db_raw = get_env("REDIS_DB", "0")
    password = get_env("REDIS_PASSWORD") or None

    try:
        port = int(port_raw)
    except ValueError as exc:
        raise ValueError(f"Invalid REDIS_PORT: {port_raw}") from exc

    try:
        database = int(db_raw)
    except ValueError as exc:
        raise ValueError(f"Invalid REDIS_DB: {db_raw}") from exc

    return RedisSettings(host=host, port=port, database=database, password=password)


def get_delay_seconds(default: float = 120.0) -> float:
    raw = get_env("WORKFLOW_DELAY_SECONDS")
    if raw is None:
        return float(default)
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"Invalid WORKFLOW_DELAY_SECONDS: {raw}") from exc


