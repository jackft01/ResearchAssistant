"""Price ingestion helpers for local fixtures."""

from __future__ import annotations

from typing import Dict

from investment_intel.db.models import Price


def price_from_dict(payload: Dict[str, object]) -> Price:
    return Price(
        ticker=str(payload["ticker"]).upper(),
        price_date=str(payload["price_date"]),
        open=float(payload["open"]) if payload.get("open") is not None else None,
        high=float(payload["high"]) if payload.get("high") is not None else None,
        low=float(payload["low"]) if payload.get("low") is not None else None,
        close=float(payload["close"]) if payload.get("close") is not None else None,
        adjusted_close=float(payload["adjusted_close"]) if payload.get("adjusted_close") is not None else None,
        volume=int(payload["volume"]) if payload.get("volume") is not None else None,
    )
