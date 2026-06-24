# Investment Intel

A local-first public-information investment research system. The first milestone focuses on a runnable local base: SQLite schema, sample fixture ingestion, starter scoring and backtest utilities, and a simple Streamlit dashboard shell.

This is research software, not financial advice. It should produce evidence-backed labels such as `Ignore`, `Watch`, and `Research Candidate`, never automatic buy/sell commands.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python jobs/init_db.py
python jobs/ingest_historical.py --fixture-dir fixtures/sample
python jobs/run_backtest.py --watchlist AAPL,MSFT,NVDA
pytest
```

Optional dashboard:

```bash
streamlit run src/investment_intel/app/dashboard.py
```

## Project Layout

- `src/investment_intel/db/`: SQLite connection, schema, and repository helpers.
- `src/investment_intel/ingest/`: source adapters and sample fixture loader.
- `src/investment_intel/parse/`: event schema and extraction entry points.
- `src/investment_intel/score/`: credibility and opportunity scoring.
- `src/investment_intel/backtest/`: event-driven backtest utilities.
- `jobs/`: local CLI jobs.
- `fixtures/sample/`: deterministic data for tests and first runs.
- `prompts/`: reusable LLM prompts for later milestones.

## Environment

Copy `.env.example` to `.env` when needed. No external API keys are required for milestone 1.
