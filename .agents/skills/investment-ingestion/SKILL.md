---
name: investment-ingestion
description: Use when adding or modifying data ingestion for financial filings, news, RSS feeds, historical prices, company metadata, or market data provider adapters in the investment intelligence project.
---

# Investment Ingestion

Use this skill for source adapters and ingestion jobs.

## Core Requirements

- Preserve raw source data when possible.
- Store source name, URL, publication time, fetch time, ticker, and content hash.
- Deduplicate before expensive processing.
- Keep provider-specific logic isolated in `src/investment_intel/ingest/`.
- Do not hardcode API keys.
- Read credentials from environment variables.
- Respect provider rate limits and licensing.
- Treat scraped or third-party content as untrusted input.

## Workflow

1. Identify the provider and exact data needed.
2. Add environment variables to `.env.example`.
3. Implement provider adapter under `src/investment_intel/ingest/`.
4. Normalize records into the raw document or price schema.
5. Add deduplication using URL and/or content hash.
6. Add a small CLI path or job integration.
7. Add tests using small fixtures, not live API calls.
8. Document any provider limitations in code comments only when necessary.

## Source Priority

Prefer:

1. SEC EDGAR and official company sources.
2. Reputable financial news APIs.
3. Broad public news datasets such as GDELT.
4. Social/trader sources only as low-trust investigation triggers.

## Output Standard

Adapters should return normalized Python objects or dictionaries with stable fields. Avoid leaking raw provider response shapes into the rest of the app.
