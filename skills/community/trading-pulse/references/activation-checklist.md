# Trading Profile Activation Checklist

## Prerequisites
- [ ] `avantis-trader-sdk` installed: `pip install avantis-trader-sdk`
- [ ] Private key in macOS Keychain
- [ ] `trading.json` at `~/.hermes/profiles/chief/trading.json`

## Steps
1. **Store key**: `security add-generic-password -s "com.hermes.trading.wallet" -a "base-wallet-private-key" -w "KEY_WITHOUT_0X" -T $(which python3)`
2. **Verify**: `security find-generic-password -s "com.hermes.trading.wallet" -a "base-wallet-private-key" -w`
3. **Activate skill**: Add `hermes-trading-agent` to `~/.hermes/profiles/chief/config.yaml` → `skills:`
4. **Add delegation config** to `config.yaml`
5. **Health check**: `echo '{"action":"health"}' | python3 ~/.hermes/skills/hermes-trading-agent/hermes_trading.py`
6. **Sandbox trade**: `echo '{"action":"sandbox_trade","trade":{"pair":"ETH/USD","direction":"long","collateral":500,"leverage":10,"strategy":"sr-breakout"}}' | python3 ...`
7. **Go live**: Change `"mode":"sandbox"` → `"mode":"live"` in `trading.json` after 10+ trades

## Cleanup
- Remove `~/.hermes/profiles/chief/trading/` directory if it exists (was incorrectly created as dir)