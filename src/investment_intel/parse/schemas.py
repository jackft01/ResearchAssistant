"""Structured event schemas."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


EVENT_TYPES = {
    "contract_rumor",
    "contract_confirmed",
    "government_contract",
    "merger_rumor",
    "merger_confirmed",
    "earnings_guidance_positive",
    "earnings_guidance_negative",
    "analyst_upgrade",
    "analyst_downgrade",
    "insider_buying",
    "insider_selling",
    "fda_or_regulatory_approval",
    "fda_or_regulatory_rejection",
    "lawsuit_or_investigation",
    "product_launch",
    "partnership",
    "other",
}

CONFIRMATION_STATUSES = {"rumor", "reported", "confirmed", "denied", "unknown"}


@dataclass(frozen=True)
class ExtractedEvent:
    ticker: str
    company_name: Optional[str]
    event_type: str
    claim: str
    event_date: Optional[str]
    expected_date: Optional[str]
    confirmation_status: str
    confidence_score: float
    materiality_score: float
    risk_score: float
    risk_flags: List[str] = field(default_factory=list)
    short_evidence: Optional[str] = None

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "ExtractedEvent":
        event = cls(
            ticker=str(payload["ticker"]).upper(),
            company_name=payload.get("company_name"),
            event_type=str(payload["event_type"]),
            claim=str(payload["claim"]),
            event_date=payload.get("event_date"),
            expected_date=payload.get("expected_date"),
            confirmation_status=str(payload.get("confirmation_status", "unknown")),
            confidence_score=float(payload["confidence_score"]),
            materiality_score=float(payload["materiality_score"]),
            risk_score=float(payload["risk_score"]),
            risk_flags=list(payload.get("risk_flags") or []),
            short_evidence=payload.get("short_evidence"),
        )
        event.validate()
        return event

    def validate(self) -> None:
        if not self.ticker:
            raise ValueError("ticker is required")
        if self.event_type not in EVENT_TYPES:
            raise ValueError(f"Unsupported event_type: {self.event_type}")
        if self.confirmation_status not in CONFIRMATION_STATUSES:
            raise ValueError(f"Unsupported confirmation_status: {self.confirmation_status}")
        for field_name in ("confidence_score", "materiality_score", "risk_score"):
            value = getattr(self, field_name)
            if value < 0 or value > 1:
                raise ValueError(f"{field_name} must be between 0 and 1")
