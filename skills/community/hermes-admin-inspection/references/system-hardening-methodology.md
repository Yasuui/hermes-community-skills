# Hermes System Hardening Methodology

## When to use
- Auditing Hermes installation health
- Cleaning up after profile/config drift
- Migrating from legacy multi-profile setups
- Post-upgrade validation
- Preparing for upstream contributions

## Core Principles

### 1. Audit-First, Diff-First
Never edit config files until you've inspected everything live.
- `hermes --version` and `hermes doctor`
- `hermes profile list` and `hermes config path`
- `hermes gateway status` and `launchctl list | grep hermes`
- Inspect ALL config files, .env files, cron jobs, auth.json, state.db
- Present findings as a table: Component | Current State | Risk | Fix | Safe to Edit?

### 2. Timestamped Backups Before Every Edit
```bash
cp ~/.hermes/config.yaml ~/.hermes/config.yaml.bak.$(date +%Y%m%d-%H%M)
cp ~/.hermes/profiles/chief/config.yaml ~/.hermes/profiles/chief/config.yaml.bak.$(date +%Y%m%d-%H%M)
```

### 3. Archive, Never Delete
```bash
TIMESTAMP=$(date +%Y%m%d)
mkdir -p /tmp/hermes-archive-$TIMESTAMP
mv ~/.hermes/profiles/<stale-profile> /tmp/hermes-archive-$TIMESTAMP/
```
Exception: cache files, temp files, node_modules can be deleted.

### 4. One Concern Per Patch
- Separate patches for config, USER.md, SOUL.md
- Show exact diff before applying
- Provide rollback command
- Validate after each patch

### 5. Maintain Running Fix Log
```bash
echo "## PATCH: description" >> ~/.hermes/reports/chief-hardening-YYYYMMDD.md
echo "- File: path" >> ...
echo "- Diff: ..." >> ...
```

### 6. Protect Active State
Never touch without explicit approval:
- `state.db`, `state.db-wal`, `state.db-shm`
- `.env` files with live API keys
- `SOUL.md`, `USER.md`
- `trading.json`, `trading.keychain`, `trading/`
- `memory_store.db`
- Active project repos (under chief/home/)

## Common Discovery Pattern

```bash
# Find all .env files
find ~/.hermes -name "*.env" -type f

# Find all config.yaml
find ~/.hermes -name "config.yaml" -type f

# Find orphan profiles
hermes profile list
ls ~/.hermes/profiles/

# Check disk usage
du -sh ~/.hermes/profiles/*/
du -sh ~/.hermes/profiles/chief/state-snapshots/*/
du -sh ~/.hermes/profiles.backup*/

# Check credential health
python3 -c "
import json
with open('auth.json') as f:
    a = json.load(f)
for p, creds in a.get('credential_pool',{}).items():
    for c in creds:
        print(f\"{p}: {c['label']} | status={c.get('last_status')}\")
"
```

## Common Issues Found

1. **Orphan profiles:** Root-level profiles (intel, forge, pulse) with full config copies but no active gateway
2. **Nested profiles:** Profiles inside `chief/home/.hermes/profiles/` from HERMES_HOME drift
3. **Duplicate .env files:** All profiles with identical 15-line .env files
4. **State snapshot bloat:** 8+ pre-update snapshots eating 600MB+
5. **Token-burning cron:** Hourly jobs retrying 429 rate limits (146 consecutive failures)
6. **Kanban references:** Orchestrator pointing to archived/nonexistent profiles
7. **Config conflicts:** Root config model_routing overriding profile config
8. **Dead model refs:** baidu/cobuddy:free, claude code, nous portal in configs after pivot away
