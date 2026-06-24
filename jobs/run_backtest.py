#!/usr/bin/env python3
"""Run a local SQLite event backtest."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from investment_intel.backtest.engine import BacktestConfig, run_backtest, summary_as_json
from investment_intel.db.connection import connect, init_database


def _csv(value: str) -> list:
    return [item.strip().upper() for item in value.split(",") if item.strip()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--watchlist", default="", help="Comma-separated ticker list.")
    parser.add_argument("--event-types", default="", help="Comma-separated event type list.")
    parser.add_argument("--min-confidence", type=float, default=0.0)
    parser.add_argument("--min-materiality", type=float, default=0.0)
    parser.add_argument("--slippage", type=float, default=0.001)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    db_path = init_database()
    config = BacktestConfig(
        watchlist=_csv(args.watchlist) or None,
        event_types=_csv(args.event_types) or None,
        min_confidence=args.min_confidence,
        min_materiality=args.min_materiality,
        slippage=args.slippage,
    )
    with connect(db_path) as conn:
        summary = run_backtest(conn, config)
    print(summary_as_json(summary))


if __name__ == "__main__":
    main()
