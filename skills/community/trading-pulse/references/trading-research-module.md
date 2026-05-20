# Trading Research Module

`trading_research.py` — structured market intelligence for the strategy learner.

## Data Model
- Query, tags, source, sentiment, date, relevance symbols, delegation provenance

## Actions
- `log_research` — store with auto-increment and dedupe
- `research_context` — filter by symbol/tag/date
- `market_narrative` — aggregate themes
- `daily_summary` — PnL + research + mentality + narrative
- `trader_mentality` — discipline, risk appetite, emotional state, timing

## Key Insight
Transforms the learner from pure PnL tracker to **contextual learner** — knows *why* you lost, not just *that* you lost.