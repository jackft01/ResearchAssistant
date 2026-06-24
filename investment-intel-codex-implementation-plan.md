# Investment Intelligence System: Codex Implementation Plan

This plan is designed for a local-first project built in VS Code with the Codex extension. The goal is to backtest public-information investment signals first, then reuse the same pipeline for daily monitoring.

This is not financial advice software. It is a research and evidence system. The app should output watch/research/ignore decisions, confidence, risks, and evidence, not automatic buy/sell orders.

## 1. Product Goal

Build a local investment intelligence system that can:

- Ingest historical and live public information.
- Extract structured company events from filings/news.
- Match events to tickers.
- Score source credibility, materiality, and risk.
- Backtest whether similar events historically led to useful forward returns.
- Produce a daily digest of current opportunities.
- Display everything in a local dashboard.

The first serious milestone is a backtest report, not live alerts.

## 2. First Version Scope

V1 should be deliberately narrow:

- US-listed equities only.
- Watchlist of 20-50 tickers.
- Sources:
  - SEC EDGAR filings.
  - GDELT historical/news discovery.
  - One market data provider for historical prices, initially free or low-cost.
  - Optional RSS feeds from company investor relations pages.
- Database:
  - SQLite.
- Dashboard:
  - Streamlit.
- LLM:
  - OpenAI API for structured event extraction and digest generation.
  - Use cheap models first.
- Trading:
  - No live trading integration.
  - No broker execution.

## 3. System Architecture

```mermaid
flowchart LR
  A["Watchlist"] --> B["Historical ingestion"]
  A --> C["Daily ingestion"]
  B --> D["Raw document store"]
  C --> D
  D --> E["Deduplication and cleaning"]
  E --> F["Event extraction"]
  F --> G["Event scoring"]
  G --> H["SQLite database"]
  H --> I["Backtest engine"]
  H --> J["Daily digest generator"]
  I --> K["Backtest report"]
  J --> L["Streamlit dashboard"]
  H --> L
```

## 4. Repo Structure

Create this repository structure:

```text
investment-intel/
  AGENTS.md
  README.md
  pyproject.toml
  .env.example
  .gitignore
  data/
    .gitkeep
  outputs/
    .gitkeep
  prompts/
    event_extraction.md
    digest_writer.md
  src/
    investment_intel/
      __init__.py
      config.py
      logging.py
      db/
        __init__.py
        connection.py
        schema.sql
        models.py
      ingest/
        __init__.py
        sec.py
        gdelt.py
        rss.py
        prices.py
      parse/
        __init__.py
        extract_events.py
        schemas.py
      score/
        __init__.py
        credibility.py
        opportunity.py
      backtest/
        __init__.py
        engine.py
        metrics.py
      digest/
        __init__.py
        daily.py
      app/
        __init__.py
        dashboard.py
  jobs/
    init_db.py
    ingest_historical.py
    run_backtest.py
    run_daily.py
  tests/
    test_event_schema.py
    test_scoring.py
    test_backtest_metrics.py
  .agents/
    skills/
      investment-backtest/
        SKILL.md
      investment-ingestion/
        SKILL.md
      investment-digest/
        SKILL.md
```

## 5. Data Model

Start with SQLite. It is enough for local backtesting and dashboard work.

Core tables:

```sql
companies(
  id INTEGER PRIMARY KEY,
  ticker TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  cik TEXT,
  sector TEXT,
  industry TEXT,
  active INTEGER NOT NULL DEFAULT 1
);

sources(
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  source_type TEXT NOT NULL,
  base_url TEXT,
  default_quality REAL NOT NULL DEFAULT 0.5
);

raw_documents(
  id INTEGER PRIMARY KEY,
  source_id INTEGER NOT NULL,
  ticker TEXT,
  url TEXT,
  title TEXT,
  published_at TEXT NOT NULL,
  fetched_at TEXT NOT NULL,
  raw_text TEXT,
  content_hash TEXT NOT NULL UNIQUE,
  metadata_json TEXT,
  FOREIGN KEY(source_id) REFERENCES sources(id)
);

events(
  id INTEGER PRIMARY KEY,
  raw_document_id INTEGER NOT NULL,
  ticker TEXT NOT NULL,
  company_name TEXT,
  event_type TEXT NOT NULL,
  claim TEXT NOT NULL,
  event_date TEXT,
  expected_date TEXT,
  confirmation_status TEXT NOT NULL,
  source_quality REAL NOT NULL,
  confidence_score REAL NOT NULL,
  materiality_score REAL NOT NULL,
  risk_score REAL NOT NULL,
  risk_flags_json TEXT NOT NULL,
  extracted_at TEXT NOT NULL,
  FOREIGN KEY(raw_document_id) REFERENCES raw_documents(id)
);

prices(
  id INTEGER PRIMARY KEY,
  ticker TEXT NOT NULL,
  price_date TEXT NOT NULL,
  open REAL,
  high REAL,
  low REAL,
  close REAL,
  adjusted_close REAL,
  volume INTEGER,
  UNIQUE(ticker, price_date)
);

backtest_runs(
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  config_json TEXT NOT NULL,
  summary_json TEXT
);

backtest_trades(
  id INTEGER PRIMARY KEY,
  run_id INTEGER NOT NULL,
  event_id INTEGER NOT NULL,
  ticker TEXT NOT NULL,
  signal_date TEXT NOT NULL,
  entry_date TEXT NOT NULL,
  entry_price REAL NOT NULL,
  exit_1d REAL,
  exit_5d REAL,
  exit_20d REAL,
  return_1d REAL,
  return_5d REAL,
  return_20d REAL,
  max_drawdown_20d REAL,
  FOREIGN KEY(run_id) REFERENCES backtest_runs(id),
  FOREIGN KEY(event_id) REFERENCES events(id)
);

daily_digests(
  id INTEGER PRIMARY KEY,
  digest_date TEXT NOT NULL UNIQUE,
  markdown TEXT NOT NULL,
  created_at TEXT NOT NULL
);
```

## 6. Event Types

Start with a small event taxonomy:

```text
contract_rumor
contract_confirmed
government_contract
merger_rumor
merger_confirmed
earnings_guidance_positive
earnings_guidance_negative
analyst_upgrade
analyst_downgrade
insider_buying
insider_selling
fda_or_regulatory_approval
fda_or_regulatory_rejection
lawsuit_or_investigation
product_launch
partnership
other
```

Each event should include:

- ticker
- company name
- event type
- claim
- expected date if present
- confirmation status: rumor, reported, confirmed, denied, unknown
- confidence score
- materiality score
- risk score
- risk flags
- source URL/reference

## 7. Backtest Design

Backtest rules:

- Use only documents published before or on the signal date.
- Entry price is next trading day's open after the event publication date.
- Calculate 1-day, 5-day, 20-day, and 60-day forward returns.
- Compare against SPY or QQQ over the same window.
- Include simple slippage, e.g. 0.1%-0.3%.
- Exclude events without valid historical price data.
- Keep every rejected event and reason for rejection.

Example backtest command:

```bash
python jobs/run_backtest.py \
  --from 2021-01-01 \
  --to 2025-12-31 \
  --watchlist AAPL,MSFT,NVDA,AMD,TSLA \
  --event-types contract_rumor,contract_confirmed,government_contract \
  --min-confidence 0.65 \
  --min-materiality 0.50
```

Example report:

```text
Backtest: contract catalysts, high confidence
Period: 2021-01-01 to 2025-12-31
Events tested: 284
Average 5D return: +1.2%
Median 5D return: +0.3%
Win rate 5D: 53.5%
Average 20D return: +2.4%
Return vs SPY 20D: +0.8%
Max drawdown 20D: -7.1%
Best sector: Industrials
Worst sector: Small-cap biotech
Conclusion: weak positive signal; needs stricter source filters
```

## 8. Live Daily Workflow

Daily run:

```bash
python jobs/run_daily.py
```

Daily workflow:

1. Load watchlist.
2. Fetch new SEC filings, GDELT articles, RSS items, and prices.
3. Store raw documents.
4. Deduplicate by URL/content hash.
5. Extract events using the same extraction pipeline as backtesting.
6. Score events.
7. Compare events against historically validated rules.
8. Generate digest.
9. Save digest to SQLite.
10. Dashboard displays digest.

## 9. Dashboard Views

Use Streamlit first.

Views:

- Daily Digest
- Event Explorer
- Backtest Results
- Company Detail
- Source Reliability
- Watchlist

The dashboard should answer:

- What happened?
- Why does it matter?
- What is the evidence?
- What is the historical performance of similar signals?
- What are the risks?
- Is this watch/research/ignore?

## 10. Prompt: Event Extraction

Save as `prompts/event_extraction.md`:

```md
You extract structured public-market events from financial news, SEC filings, company press releases, and RSS items.

Return only valid JSON matching the requested schema.

Rules:
- Use only information present in the document.
- Do not infer private or non-public information.
- Do not give investment advice.
- If the document is not relevant to the ticker, return no events.
- If a date is uncertain, use null and explain uncertainty in risk_flags.
- Prefer conservative confidence scores.
- Treat rumors, anonymous sourcing, promotional language, and social-media-only claims as higher risk.
- A confirmed company filing or official press release has higher confirmation status than a news article.

Allowed event_type values:
- contract_rumor
- contract_confirmed
- government_contract
- merger_rumor
- merger_confirmed
- earnings_guidance_positive
- earnings_guidance_negative
- analyst_upgrade
- analyst_downgrade
- insider_buying
- insider_selling
- fda_or_regulatory_approval
- fda_or_regulatory_rejection
- lawsuit_or_investigation
- product_launch
- partnership
- other

For each event, return:
- ticker
- company_name
- event_type
- claim
- event_date
- expected_date
- confirmation_status
- confidence_score from 0 to 1
- materiality_score from 0 to 1
- risk_score from 0 to 1
- risk_flags
- short_evidence
```

## 11. Prompt: Digest Writer

Save as `prompts/digest_writer.md`:

```md
Write a concise daily investment research digest from structured public-market events.

Rules:
- Do not provide buy/sell instructions.
- Use labels: Ignore, Watch, Research Candidate.
- Explain the evidence and the risk.
- Mention when the signal has or has not been supported by historical backtesting.
- Prefer plain English.
- Keep each event item short.

For each highlighted item include:
- Ticker and company
- Event
- Evidence
- Historical signal context
- Risk flags
- Suggested research label
```

## 12. `AGENTS.md`

Create `AGENTS.md` in the repository root:

```md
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
```

## 13. Skill: Investment Backtest

Create `.agents/skills/investment-backtest/SKILL.md`:

```md
---
name: investment-backtest
description: Use when building, changing, or validating historical backtests for the investment intelligence project, especially event-driven signal tests using historical news, filings, and prices.
---

# Investment Backtest

Use this skill for historical event-driven strategy testing.

## Core Requirements

- Avoid lookahead bias.
- Use only information available at or before the event timestamp.
- Default entry is the next trading day's open.
- Include 1D, 5D, 20D, and 60D forward returns where possible.
- Compare against SPY or QQQ over the same window.
- Include sample size, mean, median, win rate, benchmark-relative return, and max drawdown.
- Include rejection reasons for events that cannot be tested.
- Never describe a strategy as proven from one small backtest.

## Workflow

1. Identify the hypothesis being tested.
2. Confirm required historical inputs exist:
   - structured events
   - event publication dates
   - ticker mapping
   - historical prices
   - benchmark prices
3. Implement or update the backtest config.
4. Run a small deterministic sample first.
5. Inspect rejected events.
6. Run the larger backtest.
7. Produce a report with metrics and caveats.
8. Add or update tests for metrics and date handling.

## Output Standard

Backtest reports should include:

- hypothesis
- date range
- event filters
- number of events found
- number of events tested
- number rejected
- rejection reasons
- average and median forward returns
- win rate
- max drawdown
- benchmark-relative returns
- sector/source breakdown when available
- conclusion: promising, weak, failed, or inconclusive

## Safety

Do not optimize thresholds repeatedly on the same period without labeling it as overfit risk. When possible, split tests into development and out-of-sample periods.
```

## 14. Skill: Investment Ingestion

Create `.agents/skills/investment-ingestion/SKILL.md`:

```md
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
```

## 15. Skill: Investment Digest

Create `.agents/skills/investment-digest/SKILL.md`:

```md
---
name: investment-digest
description: Use when creating or changing the daily research digest, event summaries, dashboard presentation, or user-facing signal explanations for the investment intelligence project.
---

# Investment Digest

Use this skill for daily summaries, dashboard text, and signal explanations.

## Core Requirements

- Do not provide buy/sell commands.
- Use labels: Ignore, Watch, Research Candidate.
- Show evidence, historical context, and risk.
- Keep summaries concise and auditable.
- Prefer conservative language.
- Mention when evidence is unconfirmed, promotional, stale, or single-source.

## Digest Item Format

Each item should include:

- ticker and company
- event type
- short claim
- evidence
- confidence/materiality/risk
- historical backtest context if available
- risk flags
- label: Ignore, Watch, or Research Candidate

## Workflow

1. Load scored events for the digest date.
2. Filter out low-quality or duplicate events.
3. Sort by materiality, confidence, and historical signal performance.
4. Generate concise Markdown.
5. Save the digest to SQLite.
6. Display the digest in the dashboard.

## Tone

Use plain research language:

- "This is worth watching because..."
- "The main risk is..."
- "Similar historical events have..."

Avoid:

- "Buy now"
- "Guaranteed"
- "This will rise"
- "Inside source"
```

## 16. Initial Implementation Prompts For Codex In VS Code

Use these prompts in order.

### Prompt 1: Create Skeleton

```text
Create the repository skeleton for the investment intelligence system described in AGENTS.md. Use Python, SQLite, and Streamlit. Add pyproject.toml, .env.example, package folders, jobs, prompts, and placeholder tests. Do not implement external API calls yet. Keep the code runnable locally.
```

### Prompt 2: Add Database

```text
Implement the SQLite database layer. Create schema.sql using the tables in the plan. Add connection helpers, an init_db job, and simple repository functions for companies, sources, raw_documents, events, prices, backtest_runs, and daily_digests. Add tests for database initialization.
```

### Prompt 3: Add Sample Data

```text
Add a small fixture-based sample ingestion path that loads local JSON fixtures into raw_documents, events, and prices. This should let us test the system without external API keys.
```

### Prompt 4: Add Backtest Engine

```text
Use the investment-backtest skill. Implement the first backtest engine using existing events and prices in SQLite. Default to next trading day's open as entry. Calculate 1D, 5D, 20D, and 60D returns, benchmark-relative returns when benchmark prices exist, and max drawdown. Add tests for date handling and metrics.
```

### Prompt 5: Add Dashboard

```text
Use the investment-digest skill. Build a Streamlit dashboard with tabs for Daily Digest, Events, Backtests, and Watchlist. Read from SQLite. Keep it simple and functional.
```

### Prompt 6: Add Real Ingestion

```text
Use the investment-ingestion skill. Add SEC EDGAR ingestion for recent filings for the watchlist. Preserve raw documents, source metadata, publication time, fetch time, URL, and content hash. Do not add paid providers yet.
```

### Prompt 7: Add LLM Extraction

```text
Implement OpenAI event extraction using prompts/event_extraction.md and a strict JSON schema. Read OPENAI_API_KEY from the environment. Cache extracted events in SQLite and do not reprocess unchanged raw documents.
```

### Prompt 8: Add Historical News

```text
Use the investment-ingestion skill. Add a GDELT historical news ingestion adapter for the watchlist and date range. Store headlines/snippets/URLs as raw documents. Keep it rate-limit friendly and testable with mocked responses.
```

## 17. Development Milestones

Milestone 1: Local skeleton

- Repo exists.
- Database initializes.
- Sample data loads.
- Tests pass.

Milestone 2: Backtest from fixtures

- Events and prices can be loaded from fixtures.
- Backtest report generated.
- Metrics tested.

Milestone 3: SEC ingestion

- Can ingest recent filings for watchlist.
- Can store raw documents.
- Can extract simple event candidates.

Milestone 4: LLM extraction

- OpenAI API extracts structured events.
- Outputs cached.
- Event quality manually inspected.

Milestone 5: Historical news backtest

- GDELT or other historical news source ingested.
- Backtest produces useful report.
- False positives reviewed.

Milestone 6: Daily digest

- Daily job runs.
- Digest saved.
- Dashboard displays current events and historical context.

Milestone 7: Paid provider evaluation

- Evaluate whether FMP, Benzinga, Polygon/Massive, or Intrinio would materially improve the system.
- Add only one paid provider at a time.

## 18. Cost Control

Design choices to keep the project cheap:

- Deduplicate before LLM calls.
- Use keyword filters before LLM extraction.
- Cache every extraction.
- Use cheap OpenAI models for structured extraction.
- Keep the watchlist small.
- Run daily, not constantly.
- Use free historical sources first.
- Use local SQLite and Streamlit.

## 19. What To Ask Codex To Do First

When you open VS Code in the new repository, start with:

```text
Read AGENTS.md and the implementation plan. Build milestone 1 only: repo skeleton, SQLite schema, init_db job, sample fixture loader, and minimal tests. Do not add external APIs yet.
```

That first milestone creates a stable base. After that, build the backtest engine before live ingestion.

