# macOS Keychain Permissions — Troubleshooting

First `security` call triggers macOS permission dialog — user MUST click "Allow".

## Delete-then-Add Pattern
```bash
security delete-generic-password -s "com.hermes.trading.wallet" -a "base-wallet-private-key"
security add-generic-password -s "com.hermes.trading.wallet" -a "base-wallet-private-key" -w "0x..." -T "$(which python3)"
```

## -T Flag Mismatch
The `-T` flag must match the calling Python binary exactly. In code: `sys.executable`.

## Keychain Locked
```bash
security unlock-keychain -p "" login.keychain-db
```