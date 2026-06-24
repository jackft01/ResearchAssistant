# Investment Intel Project Instructions

## Mission

Build a local-first public-information investment research system. The system ingests filings/news/market data, extracts structured catalyst events, backtests historical signal performance, and produces a daily research digest.

This project must not provide automatic financial advice, broker execution, or buy/sell commands. Use labels such as Ignore, Watch, and Research Candidate.

## Engineering Defaults

- Use Python for ingestion, parsing, backtesting, and jobs.
- Use SQLite for the initial local database.
- Use Streamlit for the first dashboard.
- Keep source-specific logic under `src/investment_intel/ingest/`.
- Keep scoring logic under `src/investment_intel/score/`.
- Keep backtesting logic under `src/investment_intel/backtest/`.
- Store reusable prompts in `prompts/`.
- Store generated local data in `data/`.
- Store user-facing reports in `outputs/`.
- Do not commit `.env`, API keys, raw paid data, or large generated databases.

## Financial Safety Rules

- Use only public information.
- Do not imply access to inside information.
- Do not generate final recommendations like "buy now" or "sell now."
- Always include evidence and risk flags for signals.
- Prefer conservative confidence scores.
- Backtests must avoid lookahead bias.
- Live scoring must use the same rules as historical backtesting wherever possible.

## Data Rules

- Preserve raw documents when possible so extractions are auditable.
- Record source, URL, publication time, fetch time, and content hash.
- Deduplicate before LLM extraction.
- Cache LLM outputs and never reprocess unchanged documents unless the schema changes.
- Keep provider adapters replaceable.

## Backtesting Rules

- Entry date should default to the next trading day's open after event publication.
- Include 1D, 5D, 20D, and 60D forward returns when data exists.
- Compare returns against a benchmark such as SPY or QQQ.
- Include simple slippage assumptions.
- Keep rejected events and rejection reasons.
- Do not report a strategy as useful from average return alone; include median, win rate, drawdown, benchmark-relative return, and sample size.

## Coding Standards

- Prefer small, testable modules.
- Use type hints for public functions.
- Use dataclasses or Pydantic models for structured event data.
- Use parameterized SQL; do not build SQL with string concatenation.
- Add tests for scoring and backtest metrics.
- Use clear CLI arguments for jobs.

## Verification

After meaningful changes:

- Run unit tests.
- Run a small sample backtest.
- Confirm the dashboard starts if dashboard code changed.
- Confirm no secrets were written to tracked files.
