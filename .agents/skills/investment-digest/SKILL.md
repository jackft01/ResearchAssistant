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
- Prefer conservative language, unless the source is highly credible and the evidence is strong.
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
