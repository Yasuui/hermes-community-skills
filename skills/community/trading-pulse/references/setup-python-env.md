# Python Environment Setup — Trading Agent

## Prerequisites
```bash
/opt/homebrew/bin/python3 --version  # Python 3.14+ required
pip3 install avantis-trader-sdk --break-system-packages
python3 -c "import avantis_trader_sdk; print(avantis_trader_sdk.__version__)"  # 0.8.17
```

## Hermes Invocation
```bash
echo '{"action": "health"}' | python3 ~/.hermes/skills/hermes-trading-agent/hermes_trading.py
```

## Common Issues
- **`pip not found` in venv:** Use system Python (`/opt/homebrew/bin/python3`), not the Hermes venv
- **Module import errors:** Install in system site-packages, not a venv
- **SDK version:** v0.8.17 confirmed working