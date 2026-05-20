# Avantis Trader SDK — API Mismatches & Fixes (May 19, 2026)

> `avantis-trader-sdk` v0.x — Python SDK for Avantis perps on Base.
> All 7 mismatches below were discovered and fixed in the full rewrite of
> `avantis_trader.py` (361 lines). Reference for future SDK upgrades.

## Bug 1: LocalSigner Constructor

**Error:** `LocalSigner.__init__() missing 1 required positional argument: 'async_web3'`

```python
# WRONG — direct instantiation breaks
signer = LocalSigner(private_key)

# CORRECT — use client method which handles AsyncWeb3 internally
client.set_local_signer(private_key)
```

Internally, `LocalSigner.__init__(self, async_web3, private_key)` requires an
`AsyncWeb3` instance as the first arg. `set_local_signer()` creates it for you.

## Bug 2: load_contracts() is Sync

**Error:** `RuntimeError: coroutine was never awaited`

```python
# WRONG — it's not async
await client.load_contracts()

# CORRECT — synchronous call, returns dict
contracts = client.load_contracts()
```

## Bug 3: has_signer() Returns Dict, Not Bool

**Error:** `TypeError: 'dict' object is not callable` or truthy checks fail

```python
# WRONG
if await client.has_signer():  # returns dict like {"has_signer": true}

# CORRECT
result = client.has_signer()  # not async either
has_signer = result.get("has_signer", False) if isinstance(result, dict) else bool(result)
```

## Bug 4: LocalSigner.address Doesn't Exist

**Error:** `AttributeError: 'LocalSigner' object has no attribute 'address'`

```python
# WRONG
address = client.get_signer().address

# CORRECT — method, not attribute
address = client.get_signer().get_ethereum_address()
```

## Bug 5: System Python vs Hermes Venv

**Error:** `ModuleNotFoundError: No module named 'avantis_trader_sdk'`

All 6 Python scripts had `#!/usr/bin/env python3` resolving to Xcode Python 3.9
(/Library/Developer/CommandLineTools/usr/bin/python3). The SDK is only installed
in the Hermes venv.

```bash
# WRONG shebang
#!/usr/bin/env python3

# CORRECT — hardcoded venv path
#!/Users/agentos/.hermes/hermes-agent/venv/bin/python3.11
```

## Bug 6: RPC URL Unresolvable

**Error:** DNS failure on `https://rpc.avantis.xyz`

```python
# WRONG — domain doesn't resolve
PROVIDER_URL = "https://rpc.avantis.xyz"

# CORRECT — Base mainnet public RPC
PROVIDER_URL = "https://mainnet.base.org"  # chain ID 8453
```

## Bug 7: L1 RPC Typo

```python
# WRONG — .org instead of .com
L1_PROVIDER_URL = "https://eth.llamarpc.org"

# CORRECT
L1_PROVIDER_URL = "https://eth.llamarpc.com"
```

## Verified Working Actions (Post-Fix)

All 15 actions tested and passing:
- `status`: connected, chain_id 8453, rpc_ok true
- `address`: 0x1791e9C595Afb2Dbb18Ec1bB0F384E4e75Ef4b47
- `balance`: ETH 0.0, USDC 0.0 (unfunded wallet)
- `health`: all 4 modules healthy, v2.0.0
- `sandbox_trade`: fills correctly with per-pair volatility
- `sandbox_pressure_test`: 20 trades, 1.8% max drawdown, SURVIVED
- All query/research/strategy actions: working

## Status Action Simplification

The `status` handler was rewritten to avoid creating a full async client
(just to check if keys exist). It now:
1. Checks keychain file for stored key via `security find-generic-password`
2. Derives address from key via `eth_account.Account.from_key()`
3. Tests RPC with a simple `eth_chainId` call
4. Returns `connected: true, rpc_ok: true, chain_id: 8453`

No `TraderClient` or `LocalSigner` instantiation needed for status checks.