# Dedicated Keychain File Pattern

## Why Not System Keychain

The macOS system/login keychain requires GUI authentication prompts and can cause silent failures in headless CLI environments. For the trading agent, we use a **dedicated `.keychain` file** that the agent fully controls.

## Setup

```bash
security create-keychain -p "" ~/.hermes/profiles/chief/trading.keychain

security add-generic-password \
  -s "com.hermes.trading.wallet" \
  -a "base-wallet-private-key" \
  -w "0xYOUR_PRIVATE_KEY" \
  -T /opt/homebrew/bin/python3 \
  ~/.hermes/profiles/chief/trading.keychain
```

## Python Retrieval

```python
import subprocess, os

def keychain_load_private_key() -> str | None:
    result = subprocess.run([
        "security", "find-generic-password",
        "-s", "com.hermes.trading.wallet",
        "-a", "base-wallet-private-key", "-w"
    ], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None
```

## Pitfalls

| Issue | Fix |
|-------|-----|
| `security` sandbox block | Use `-T` flag pointing to calling Python binary |
| Duplicate item error | `delete-generic-password` before `add-generic-password` |
| Keychain lock timeout | Add `-l ""` to `create-keychain` |