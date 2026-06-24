#!/usr/bin/env python3
"""Load local historical fixture data."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from investment_intel.db.connection import connect, init_database
from investment_intel.ingest.fixtures import load_fixture_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture-dir", default="fixtures/sample", help="Directory containing sample JSON fixtures.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    db_path = init_database()
    with connect(db_path) as conn:
        counts = load_fixture_dir(conn, Path(args.fixture_dir))
    print(f"Loaded fixtures into {db_path}: {counts}")


if __name__ == "__main__":
    main()
