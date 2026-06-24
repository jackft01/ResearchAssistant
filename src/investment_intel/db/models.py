"""Dataclasses and small repository helpers for SQLite tables."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional


@dataclass(frozen=True)
class Company:
    ticker: str
    name: str
    cik: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    active: int = 1


@dataclass(frozen=True)
class Source:
    name: str
    source_type: str
    base_url: Optional[str] = None
    default_quality: float = 0.5


@dataclass(frozen=True)
class RawDocument:
    source_id: int
    ticker: Optional[str]
    url: Optional[str]
    title: Optional[str]
    published_at: str
    fetched_at: str
    raw_text: Optional[str]
    content_hash: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class EventRecord:
    raw_document_id: int
    ticker: str
    company_name: Optional[str]
    event_type: str
    claim: str
    event_date: Optional[str]
    expected_date: Optional[str]
    confirmation_status: str
    source_quality: float
    confidence_score: float
    materiality_score: float
    risk_score: float
    risk_flags: List[str]
    extracted_at: str


@dataclass(frozen=True)
class Price:
    ticker: str
    price_date: str
    open: Optional[float]
    high: Optional[float]
    low: Optional[float]
    close: Optional[float]
    adjusted_close: Optional[float]
    volume: Optional[int]


def upsert_company(conn: sqlite3.Connection, company: Company) -> int:
    conn.execute(
        """
        INSERT INTO companies(ticker, name, cik, sector, industry, active)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(ticker) DO UPDATE SET
          name=excluded.name,
          cik=excluded.cik,
          sector=excluded.sector,
          industry=excluded.industry,
          active=excluded.active
        """,
        (company.ticker, company.name, company.cik, company.sector, company.industry, company.active),
    )
    return int(conn.execute("SELECT id FROM companies WHERE ticker = ?", (company.ticker,)).fetchone()["id"])


def upsert_source(conn: sqlite3.Connection, source: Source) -> int:
    row = conn.execute(
        "SELECT id FROM sources WHERE name = ? AND source_type = ?",
        (source.name, source.source_type),
    ).fetchone()
    if row:
        conn.execute(
            "UPDATE sources SET base_url = ?, default_quality = ? WHERE id = ?",
            (source.base_url, source.default_quality, row["id"]),
        )
        return int(row["id"])
    cur = conn.execute(
        "INSERT INTO sources(name, source_type, base_url, default_quality) VALUES (?, ?, ?, ?)",
        (source.name, source.source_type, source.base_url, source.default_quality),
    )
    return int(cur.lastrowid)


def insert_raw_document(conn: sqlite3.Connection, document: RawDocument) -> int:
    metadata_json = json.dumps(document.metadata or {}, sort_keys=True)
    conn.execute(
        """
        INSERT OR IGNORE INTO raw_documents(
          source_id, ticker, url, title, published_at, fetched_at, raw_text, content_hash, metadata_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            document.source_id,
            document.ticker,
            document.url,
            document.title,
            document.published_at,
            document.fetched_at,
            document.raw_text,
            document.content_hash,
            metadata_json,
        ),
    )
    return int(
        conn.execute(
            "SELECT id FROM raw_documents WHERE content_hash = ?",
            (document.content_hash,),
        ).fetchone()["id"]
    )


def insert_event(conn: sqlite3.Connection, event: EventRecord) -> int:
    existing = conn.execute(
        """
        SELECT id FROM events
        WHERE raw_document_id = ? AND ticker = ? AND event_type = ? AND claim = ?
        """,
        (event.raw_document_id, event.ticker, event.event_type, event.claim),
    ).fetchone()
    if existing:
        return int(existing["id"])
    cur = conn.execute(
        """
        INSERT INTO events(
          raw_document_id, ticker, company_name, event_type, claim, event_date, expected_date,
          confirmation_status, source_quality, confidence_score, materiality_score, risk_score,
          risk_flags_json, extracted_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event.raw_document_id,
            event.ticker,
            event.company_name,
            event.event_type,
            event.claim,
            event.event_date,
            event.expected_date,
            event.confirmation_status,
            event.source_quality,
            event.confidence_score,
            event.materiality_score,
            event.risk_score,
            json.dumps(event.risk_flags, sort_keys=True),
            event.extracted_at,
        ),
    )
    return int(cur.lastrowid)


def upsert_price(conn: sqlite3.Connection, price: Price) -> int:
    conn.execute(
        """
        INSERT INTO prices(ticker, price_date, open, high, low, close, adjusted_close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(ticker, price_date) DO UPDATE SET
          open=excluded.open,
          high=excluded.high,
          low=excluded.low,
          close=excluded.close,
          adjusted_close=excluded.adjusted_close,
          volume=excluded.volume
        """,
        (
            price.ticker,
            price.price_date,
            price.open,
            price.high,
            price.low,
            price.close,
            price.adjusted_close,
            price.volume,
        ),
    )
    return int(
        conn.execute(
            "SELECT id FROM prices WHERE ticker = ? AND price_date = ?",
            (price.ticker, price.price_date),
        ).fetchone()["id"]
    )


def create_backtest_run(conn: sqlite3.Connection, name: str, started_at: str, config: Dict[str, Any]) -> int:
    cur = conn.execute(
        "INSERT INTO backtest_runs(name, started_at, config_json) VALUES (?, ?, ?)",
        (name, started_at, json.dumps(config, sort_keys=True)),
    )
    return int(cur.lastrowid)


def finish_backtest_run(conn: sqlite3.Connection, run_id: int, finished_at: str, summary: Dict[str, Any]) -> None:
    conn.execute(
        "UPDATE backtest_runs SET finished_at = ?, summary_json = ? WHERE id = ?",
        (finished_at, json.dumps(summary, sort_keys=True), run_id),
    )


def upsert_daily_digest(conn: sqlite3.Connection, digest_date: str, markdown: str, created_at: str) -> int:
    conn.execute(
        """
        INSERT INTO daily_digests(digest_date, markdown, created_at)
        VALUES (?, ?, ?)
        ON CONFLICT(digest_date) DO UPDATE SET
          markdown=excluded.markdown,
          created_at=excluded.created_at
        """,
        (digest_date, markdown, created_at),
    )
    return int(conn.execute("SELECT id FROM daily_digests WHERE digest_date = ?", (digest_date,)).fetchone()["id"])


def list_rows(conn: sqlite3.Connection, table: str) -> List[sqlite3.Row]:
    allowed = {
        "companies",
        "sources",
        "raw_documents",
        "events",
        "prices",
        "backtest_runs",
        "daily_digests",
    }
    if table not in allowed:
        raise ValueError(f"Unsupported table: {table}")
    return list(conn.execute(f"SELECT * FROM {table}"))


def bulk_upsert_prices(conn: sqlite3.Connection, prices: Iterable[Price]) -> int:
    count = 0
    for price in prices:
        upsert_price(conn, price)
        count += 1
    return count
