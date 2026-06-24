"""SQLite connection and schema initialization."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from investment_intel.config import get_config


SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def connect(db_path: Optional[Path] = None) -> sqlite3.Connection:
    path = db_path or get_config().db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database(db_path: Optional[Path] = None) -> Path:
    path = db_path or get_config().db_path
    with connect(path) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    return path
