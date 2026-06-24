"""Simple digest generator for stored events."""

from __future__ import annotations

import sqlite3
from typing import List, Optional

from investment_intel.score.opportunity import research_label


def latest_saved_digest(conn: sqlite3.Connection) -> Optional[sqlite3.Row]:
    return conn.execute(
        """
        SELECT digest_date, markdown, created_at
        FROM daily_digests
        ORDER BY digest_date DESC, id DESC
        LIMIT 1
        """
    ).fetchone()


def build_digest_markdown(conn: sqlite3.Connection, limit: int = 10) -> str:
    rows = list(
        conn.execute(
            """
            SELECT events.*, raw_documents.title, raw_documents.url, raw_documents.published_at
            FROM events
            JOIN raw_documents ON raw_documents.id = events.raw_document_id
            ORDER BY events.materiality_score DESC, events.confidence_score DESC
            LIMIT ?
            """,
            (limit,),
        )
    )
    if not rows:
        return "# Daily Digest\n\nNo scored events found."

    lines: List[str] = ["# Daily Digest", ""]
    for row in rows:
        label = research_label(row["confidence_score"], row["materiality_score"], row["risk_score"])
        lines.extend(
            [
                f"## {row['ticker']} - {label}",
                f"- Event: {row['event_type']}",
                f"- Claim: {row['claim']}",
                f"- Evidence: {row['title'] or row['url'] or 'Stored source document'}",
                f"- Scores: confidence {row['confidence_score']:.2f}, materiality {row['materiality_score']:.2f}, risk {row['risk_score']:.2f}",
                "",
            ]
        )
    return "\n".join(lines).strip() + "\n"
