"""Load deterministic local fixture data."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Dict

import sqlite3

from investment_intel.db.models import (
    Company,
    EventRecord,
    RawDocument,
    Source,
    bulk_upsert_prices,
    insert_event,
    insert_raw_document,
    upsert_company,
    upsert_source,
)
from investment_intel.ingest.prices import price_from_dict


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _hash_document(text: str, url: str) -> str:
    return hashlib.sha256(f"{url}\n{text}".encode("utf-8")).hexdigest()


def load_fixture_dir(conn: sqlite3.Connection, fixture_dir: Path) -> Dict[str, int]:
    fixture_dir = Path(fixture_dir)
    now = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    counts = {"companies": 0, "sources": 0, "raw_documents": 0, "events": 0, "prices": 0}

    for payload in _load_json(fixture_dir / "companies.json"):
        upsert_company(conn, Company(**payload))
        counts["companies"] += 1

    source_ids: Dict[str, int] = {}
    for payload in _load_json(fixture_dir / "sources.json"):
        source_id = upsert_source(conn, Source(**payload))
        source_ids[payload["name"]] = source_id
        counts["sources"] += 1

    raw_document_ids: Dict[str, int] = {}
    for payload in _load_json(fixture_dir / "raw_documents.json"):
        source_id = source_ids[payload["source_name"]]
        raw_text = payload.get("raw_text") or ""
        content_hash = payload.get("content_hash") or _hash_document(raw_text, payload.get("url") or "")
        doc_id = insert_raw_document(
            conn,
            RawDocument(
                source_id=source_id,
                ticker=payload.get("ticker"),
                url=payload.get("url"),
                title=payload.get("title"),
                published_at=payload["published_at"],
                fetched_at=payload.get("fetched_at") or now,
                raw_text=raw_text,
                content_hash=content_hash,
                metadata=payload.get("metadata") or {},
            ),
        )
        raw_document_ids[payload["fixture_id"]] = doc_id
        counts["raw_documents"] += 1

    for payload in _load_json(fixture_dir / "events.json"):
        insert_event(
            conn,
            EventRecord(
                raw_document_id=raw_document_ids[payload["raw_document_fixture_id"]],
                ticker=payload["ticker"].upper(),
                company_name=payload.get("company_name"),
                event_type=payload["event_type"],
                claim=payload["claim"],
                event_date=payload.get("event_date"),
                expected_date=payload.get("expected_date"),
                confirmation_status=payload["confirmation_status"],
                source_quality=float(payload["source_quality"]),
                confidence_score=float(payload["confidence_score"]),
                materiality_score=float(payload["materiality_score"]),
                risk_score=float(payload["risk_score"]),
                risk_flags=list(payload.get("risk_flags") or []),
                extracted_at=payload.get("extracted_at") or now,
            ),
        )
        counts["events"] += 1

    prices = [price_from_dict(payload) for payload in _load_json(fixture_dir / "prices.json")]
    counts["prices"] = bulk_upsert_prices(conn, prices)
    conn.commit()
    return counts
