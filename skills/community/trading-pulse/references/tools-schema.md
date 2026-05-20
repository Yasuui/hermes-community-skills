# Hermes Trading Agent — Tool Schema

All 19 actions recognized by the unified launcher (`hermes_trading.py`).

## Avantis Trading
- `setup` — Store private key in Keychain
- `disconnect` — Remove key from Keychain
- `status` — Check connection
- `address` — Get derived address
- `balance` — ETH + USDC
- `usdc_balance` — USDC only
- `positions` — Open positions
- `markets` — Available pairs
- `price` — Mark price for pair
- `funding_rate` — Funding rate
- `trade` — Open leveraged position
- `close` — Close position

## Strategy Learning
- `log_trade` — Log trade for learning
- `stats` — Performance summary
- `evolve` — Analyze loss patterns

## Sandbox
- `sandbox_trade` — Simulate trade
- `sandbox_summary` — PnL summary
- `sandbox_reset` — Reset to $10K
- `sandbox_prices` — Price feed

## Utility
- `health` — Service health
- `help` — List all actions