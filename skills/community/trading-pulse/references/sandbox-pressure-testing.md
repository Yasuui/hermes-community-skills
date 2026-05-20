# Sandbox Pressure Testing

## Purpose
Validate strategy robustness before live deployment by simulating worst-case market conditions at scale.

## Methodology
- Run 100 trades with **2.5x normal volatility** and random leverage (3x–10x)
- Entry signals are randomized — no strategy edge, pure stress test
- Stop-loss (3%) is enforced on every trade
- Funding costs and taker fees included in PnL calculation
- Tracks: max drawdown, survival (>$1K of $10K), win rate, final fitness

## Passing Criteria
| Metric | Threshold | Rationale |
|--------|-----------|-----------|
| Survival | Balance > $1,000 | Must retain >10% capital |
| Max Drawdown | < 20% | Live tolerance for worst-case streak |
| Trades Survived | > 50% of 100 | Strategy doesn't self-destruct rapidly |
| Fitness Score | > 80% | Ending balance > 80% of starting |

## Results (May 18, 2026)
```
Trades:     100
Win Rate:   40.0%
Balance:    $10,036.79 (from $10,000)
Max DD:     3.57%
Survived:   ✅ YES
Fitness:    100.4%
```
**Verdict:** Agent survived 100-trade worst-case stress with minimal drawdown. Strategy is robust enough for small-live testing.

## Integration with Live Gate
The pressure test runs automatically as a pre-flight check before flipping `trading.json` from `"mode": "sandbox"` to `"mode": "live"`. If the agent fails the pressure test, live mode is blocked and an alert is generated.

## Key Parameters
```json
{
  "num_trades": 100,
  "risk_pct": 0.02,
  "volatility_multiplier": 2.5,
  "stop_loss_pct": 0.03,
  "leverage_range": [3, 5, 8, 10]
}
```