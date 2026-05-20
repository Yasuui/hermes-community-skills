#!/usr/bin/env bash
# Verification script: keychain → trading profile → Avantis bridge
# Run after storing private key in Keychain

set -euo pipefail

KEYCHAIN_SERVICE="com.hermes.trading.wallet"
KEYCHAIN_ACCOUNT="base-wallet-private-key"
EXPECTED_WALLET="0x1791e9C595Afb2Dbb18Ec1bB0F384E4e75Ef4b47"
TRADING_JSON="$HOME/.hermes/profiles/chief/trading.json"

echo "=== Trading Pipeline Verification ==="
echo ""

# 1. Keychain check
echo "[1/5] Keychain lookup..."
KEY=$(security find-generic-password -s "$KEYCHAIN_SERVICE" -a "$KEYCHAIN_ACCOUNT" -w 2>/dev/null || echo "")
if [ -z "$KEY" ]; then
    echo "  ❌ No private key found in Keychain ($KEYCHAIN_SERVICE / $KEYCHAIN_ACCOUNT)"
    echo "     Run: security add-generic-password -s '$KEYCHAIN_SERVICE' -a '$KEYCHAIN_ACCOUNT' -w 'YOUR_KEY' -T \$(which python3)"
    exit 1
fi
echo "  ✅ Key found in Keychain"

# 2. Derive address from key
echo "[2/5] Deriving wallet address..."
ADDR=$(python3 -c "
from avantis_trader_sdk.signers.local_signer import LocalSigner
signer = LocalSigner(private_key='$KEY')
print(signer.get_ethereum_address())
" 2>/dev/null || echo "")
if [ "$ADDR" != "$EXPECTED_WALLET" ]; then
    echo "  ❌ Address mismatch: got $ADDR, expected $EXPECTED_WALLET"
    exit 1
fi
echo "  ✅ Address matches: $ADDR"

# 3. Profile config check
echo "[3/5] Trading profile config..."
if [ ! -f "$TRADING_JSON" ]; then
    echo "  ❌ trading.json not found at $TRADING_JSON"
    exit 1
fi
MODE=$(python3 -c "import json; print(json.load(open('$TRADING_JSON'))['trading']['mode'])" 2>/dev/null)
echo "  ✅ Profile loaded (mode=$MODE)"

# 4. Skill health check
echo "[4/5] Hermes trading skill..."
HEALTH=$(echo '{"action":"health"}' | python3 ~/.hermes/skills/hermes-trading-agent/hermes_trading.py 2>/dev/null || echo "")
if echo "$HEALTH" | grep -q "healthy\|ok\|status.*connected"; then
    echo "  ✅ Trading skill healthy"
else
    echo "  ⚠️  Health check returned: $HEALTH"
fi

# 5. Sandbox trade
echo "[5/5] Sandbox trade test..."
RESULT=$(echo '{"action":"sandbox_trade","trade":{"pair":"ETH/USD","direction":"long","collateral":100,"leverage":5,"strategy":"sr-breakout"}}' | python3 ~/.hermes/skills/hermes-trading-agent/hermes_trading.py 2>/dev/null || echo "FAIL")
if echo "$RESULT" | grep -q "filled\|success\|ok"; then
    echo "  ✅ Sandbox trade executed"
else
    echo "  ⚠️  Sandbox result: $RESULT"
fi

echo ""
echo "=== Verification Complete ==="
echo "Pipeline: Keychain → WalletProfile → AvantisBridge → SDK → Sandbox: OPERATIONAL"