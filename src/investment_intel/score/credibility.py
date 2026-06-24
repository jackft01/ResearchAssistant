"""Source credibility scoring."""

from __future__ import annotations


def credibility_score(source_quality: float, confirmation_status: str) -> float:
    status_bonus = {
        "confirmed": 0.20,
        "reported": 0.05,
        "unknown": 0.0,
        "rumor": -0.20,
        "denied": -0.35,
    }.get(confirmation_status, 0.0)
    return max(0.0, min(1.0, source_quality + status_bonus))
