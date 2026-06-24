"""First local backtest engine using events and prices from SQLite."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Sequence

import sqlite3

from investment_intel.backtest.metrics import max_drawdown, simple_return, summarize_returns
from investment_intel.db.models import create_backtest_run, finish_backtest_run


@dataclass(frozen=True)
class BacktestConfig:
    name: str = "fixture backtest"
    watchlist: Optional[Sequence[str]] = None
    event_types: Optional[Sequence[str]] = None
    min_confidence: float = 0.0
    min_materiality: float = 0.0
    slippage: float = 0.001


def _placeholders(values: Sequence[str]) -> str:
    return ", ".join("?" for _ in values)


def fetch_candidate_events(conn: sqlite3.Connection, config: BacktestConfig) -> List[sqlite3.Row]:
    clauses = ["confidence_score >= ?", "materiality_score >= ?"]
    params: List[object] = [config.min_confidence, config.min_materiality]
    if config.watchlist:
        tickers = [ticker.upper() for ticker in config.watchlist]
        clauses.append(f"events.ticker IN ({_placeholders(tickers)})")
        params.extend(tickers)
    if config.event_types:
        clauses.append(f"events.event_type IN ({_placeholders(list(config.event_types))})")
        params.extend(config.event_types)
    sql = f"""
        SELECT events.*, raw_documents.published_at
        FROM events
        JOIN raw_documents ON raw_documents.id = events.raw_document_id
        WHERE {" AND ".join(clauses)}
        ORDER BY raw_documents.published_at, events.id
    """
    return list(conn.execute(sql, params))


def _prices_after(conn: sqlite3.Connection, ticker: str, signal_date: str) -> List[sqlite3.Row]:
    return list(
        conn.execute(
            """
            SELECT * FROM prices
            WHERE ticker = ? AND price_date > date(?)
            ORDER BY price_date
            """,
            (ticker, signal_date[:10]),
        )
    )


def evaluate_event(conn: sqlite3.Connection, event: sqlite3.Row, slippage: float = 0.001) -> Optional[Dict[str, object]]:
    prices = _prices_after(conn, event["ticker"], event["published_at"])
    if len(prices) < 2:
        return None
    entry = prices[0]
    entry_price = entry["open"]
    if entry_price is None or entry_price <= 0:
        return None

    def exit_close(days: int) -> Optional[float]:
        index = days
        if index >= len(prices):
            return None
        return prices[index]["close"]

    exit_1d = exit_close(1)
    exit_5d = exit_close(5)
    exit_20d = exit_close(20)
    drawdown_prices = [row["close"] for row in prices[:21] if row["close"] is not None]
    return {
        "event_id": event["id"],
        "ticker": event["ticker"],
        "signal_date": event["published_at"][:10],
        "entry_date": entry["price_date"],
        "entry_price": entry_price,
        "exit_1d": exit_1d,
        "exit_5d": exit_5d,
        "exit_20d": exit_20d,
        "return_1d": simple_return(entry_price, exit_1d, slippage),
        "return_5d": simple_return(entry_price, exit_5d, slippage),
        "return_20d": simple_return(entry_price, exit_20d, slippage),
        "max_drawdown_20d": max_drawdown([entry_price] + drawdown_prices),
    }


def run_backtest(conn: sqlite3.Connection, config: BacktestConfig) -> Dict[str, object]:
    started_at = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    run_id = create_backtest_run(conn, config.name, started_at, config.__dict__)
    candidates = fetch_candidate_events(conn, config)
    trades: List[Dict[str, object]] = []
    rejected = 0
    for event in candidates:
        trade = evaluate_event(conn, event, config.slippage)
        if trade is None:
            rejected += 1
            continue
        trades.append(trade)
        conn.execute(
            """
            INSERT INTO backtest_trades(
              run_id, event_id, ticker, signal_date, entry_date, entry_price,
              exit_1d, exit_5d, exit_20d, return_1d, return_5d, return_20d, max_drawdown_20d
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                trade["event_id"],
                trade["ticker"],
                trade["signal_date"],
                trade["entry_date"],
                trade["entry_price"],
                trade["exit_1d"],
                trade["exit_5d"],
                trade["exit_20d"],
                trade["return_1d"],
                trade["return_5d"],
                trade["return_20d"],
                trade["max_drawdown_20d"],
            ),
        )
    summary = {
        "run_id": run_id,
        "events_found": len(candidates),
        "events_tested": len(trades),
        "events_rejected": rejected,
        "returns_1d": summarize_returns(trade["return_1d"] for trade in trades),
        "returns_5d": summarize_returns(trade["return_5d"] for trade in trades),
        "returns_20d": summarize_returns(trade["return_20d"] for trade in trades),
    }
    finish_backtest_run(conn, run_id, datetime.utcnow().isoformat(timespec="seconds") + "Z", summary)
    conn.commit()
    return summary


def summary_as_json(summary: Dict[str, object]) -> str:
    return json.dumps(summary, indent=2, sort_keys=True)
