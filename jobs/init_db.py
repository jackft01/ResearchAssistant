#!/usr/bin/env python3
"""Initialize the local SQLite database."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from investment_intel.db.connection import init_database


def main() -> None:
    path = init_database()
    print(f"Initialized database at {path}")


if __name__ == "__main__":
    main()
