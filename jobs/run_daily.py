#!/usr/bin/env python3
"""Generate and store a daily digest from current local events."""

from __future__ import annotations

import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from investment_intel.db.connection import connect, init_database
from investment_intel.db.models import upsert_daily_digest
from investment_intel.digest.daily import build_digest_markdown


def main() -> None:
    db_path = init_database()
    with connect(db_path) as conn:
        markdown = build_digest_markdown(conn)
        digest_id = upsert_daily_digest(
            conn,
            digest_date=date.today().isoformat(),
            markdown=markdown,
            created_at=datetime.utcnow().isoformat(timespec="seconds") + "Z",
        )
        conn.commit()
    print(f"Saved daily digest {digest_id} to {db_path}")


if __name__ == "__main__":
    main()
