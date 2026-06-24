PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS companies(
  id INTEGER PRIMARY KEY,
  ticker TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  cik TEXT,
  sector TEXT,
  industry TEXT,
  active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sources(
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  source_type TEXT NOT NULL,
  base_url TEXT,
  default_quality REAL NOT NULL DEFAULT 0.5
);

CREATE TABLE IF NOT EXISTS raw_documents(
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

CREATE TABLE IF NOT EXISTS events(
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

CREATE TABLE IF NOT EXISTS prices(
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

CREATE TABLE IF NOT EXISTS backtest_runs(
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  config_json TEXT NOT NULL,
  summary_json TEXT
);

CREATE TABLE IF NOT EXISTS backtest_trades(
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

CREATE TABLE IF NOT EXISTS daily_digests(
  id INTEGER PRIMARY KEY,
  digest_date TEXT NOT NULL UNIQUE,
  markdown TEXT NOT NULL,
  created_at TEXT NOT NULL
);
