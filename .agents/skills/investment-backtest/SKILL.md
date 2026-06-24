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
