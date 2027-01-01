"""FastAPI dependency providers for settings and SQLite connections."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from functools import lru_cache

from fastapi import Depends

from core.config import Settings
from core.db import get_connection


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings.from_env()
    settings.ensure_directories()
    return settings


def get_db(
    settings: Settings = Depends(get_settings),
) -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection(settings.db_path)
    try:
        yield conn
    finally:
        conn.close()
