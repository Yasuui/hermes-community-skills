from typing import Optional

# Template for trading sub-profile instantiation
# Copy to ~/.hermes/profiles/chief/trading.json and fill in values

TRADING_PROFILE_TEMPLATE = {
    "name": "trader",
    "description": "Dedicated Avantis perpetual trading agent on Base. Sandbox-first.",
    "model": "openai/gpt-4o-mini",
    "provider": "openrouter",
    "trading": {
        "enabled": True,
        "wallet": "0x1791e9C595Afb2Dbb18Ec1bB0F384E4e75Ef4b47",
        "network": "base",
        "mode": "sandbox",  # CHANGE TO 'live' AFTER 10+ SANDBOX TRADES
        "keychain_service": "com.hermes.trading.wallet",
        "keychain_account": "base-wallet-private-key",
        "strategy_engine": {
            "log_path": "~/.hermes/profiles/chief/trading/",
            "min_trades_for_evolution": 10,
            "risk_per_trade_pct": 2,
            "max_leverage": 10
        },
        "skills": ["hermes-trading-agent"]
    },
    "features": {
        "memory": True,
        "kanban": True,
        "delegation": True
    }
}


def validate_profile(profile: dict) -> list[str]:
    """Validate a trading profile config. Returns list of errors."""
    errors = []

    if "trading" not in profile:
        errors.append("Missing 'trading' section")
        return errors

    t = profile["trading"]
    required = ["enabled", "wallet", "network", "mode",
                "keychain_service", "keychain_account", "strategy_engine", "skills"]
    for key in required:
        if key not in t:
            errors.append(f"Missing required field: {key}")

    if "wallet" in t and not t["wallet"].startswith("0x"):
        errors.append("Wallet must start with 0x")

    if "mode" in t and t["mode"] not in ("sandbox", "live"):
        errors.append(f"Invalid mode '{t['mode']}': must be 'sandbox' or 'live'")

    se = t.get("strategy_engine", {})
    if "min_trades_for_evolution" in se and se["min_trades_for_evolution"] < 5:
        errors.append("min_trades_for_evolution should be >= 5 for reliable stats")

    if "max_leverage" in se and se["max_leverage"] > 50:
        errors.append(f"max_leverage={se['max_leverage']} is dangerously high; recommend <= 20")

    return errors