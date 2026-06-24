"""Opportunity labels for research workflows."""

from __future__ import annotations


def opportunity_score(confidence: float, materiality: float, risk: float) -> float:
    raw = (0.45 * confidence) + (0.45 * materiality) - (0.25 * risk)
    return max(0.0, min(1.0, raw))


def research_label(confidence: float, materiality: float, risk: float) -> str:
    score = opportunity_score(confidence, materiality, risk)
    if risk >= 0.8 or confidence < 0.35:
        return "Ignore"
    if score >= 0.55 and materiality >= 0.5:
        return "Research Candidate"
    if score >= 0.30:
        return "Watch"
    return "Ignore"
