"""Streamlit dashboard for local investment intel data."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from investment_intel.config import get_config
from investment_intel.db.connection import connect, init_database
from investment_intel.digest.daily import build_digest_markdown, latest_saved_digest


def main() -> None:
    import streamlit as st

    config = get_config()
    init_database(config.db_path)
    conn = connect(config.db_path)

    st.set_page_config(page_title="Investment Intel", layout="wide")
    st.title("Investment Intel")
    st.caption(f"Database: {config.db_path}")

    tabs = st.tabs(["Daily Digest", "Events", "Backtests", "Watchlist"])
    with tabs[0]:
        saved_digest = latest_saved_digest(conn)
        if saved_digest:
            st.caption(f"Saved digest for {saved_digest['digest_date']} created at {saved_digest['created_at']}")
            st.markdown(saved_digest["markdown"])
        else:
            st.caption("No saved digest found yet. Showing a live preview from stored events.")
            st.markdown(build_digest_markdown(conn))
    with tabs[1]:
        rows = conn.execute(
            """
            SELECT ticker, event_type, claim, confirmation_status, confidence_score, materiality_score, risk_score
            FROM events
            ORDER BY id DESC
            """
        ).fetchall()
        st.dataframe([dict(row) for row in rows], use_container_width=True)
    with tabs[2]:
        runs = conn.execute("SELECT id, name, started_at, finished_at, summary_json FROM backtest_runs ORDER BY id DESC").fetchall()
        st.dataframe([dict(row) for row in runs], use_container_width=True)
    with tabs[3]:
        companies = conn.execute("SELECT ticker, name, sector, industry, active FROM companies ORDER BY ticker").fetchall()
        st.dataframe([dict(row) for row in companies], use_container_width=True)


if __name__ == "__main__":
    main()
