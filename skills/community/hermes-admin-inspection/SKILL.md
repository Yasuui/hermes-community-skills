---
name: hermes-admin-inspection
description: "Read-only inspection of a Hermes Agent install: profiles, memory file sizes, database health, and config shape errors."
version: 2.0.0
category: devops
license: MIT
platforms: [linux, macos]
requires:
  - "Hermes Agent"
tags: [devops, administration, inspection, troubleshooting, profile-management]
tested: schema-only
tested_note: Frontmatter and file references validated. The commands were not run against a live Hermes install.
---

# Hermes Admin Inspection

Inspect a Hermes Agent install without changing it. Every command below only reads.

## When to use

- Checking that several profiles exist and are separate.
- Finding where sessions, memories, skills and databases live.
- Working out why a provider crashes when its API key is valid.
- Taking a before and after reading around an upgrade.

## Safety

- Never print `.env`, `auth.json` or any credential file. Check that a file exists and check its permissions. Do not read its contents into the conversation.
- Memory files hold personal data. Report their size, not their text, unless the user asks for the text.
- Open databases read-only. Do not delete `.lock`, `-wal` or `-shm` files while Hermes is running.
- Propose fixes and wait for approval. This skill does not edit config.

## Steps

### 1. Run the built-in check

```bash
hermes doctor
```

### 2. List profiles

```bash
for p in "$HOME"/.hermes/profiles/*/; do
  [ -d "$p" ] || continue
  printf '%s sessions=%s skills=%s\n' "$(basename "$p")" \
    "$(ls -1 "$p/sessions" 2>/dev/null | wc -l | tr -d ' ')" \
    "$(ls -1 "$p/skills" 2>/dev/null | wc -l | tr -d ' ')"
done
```

### 3. Check sizes for one profile

```bash
PROFILE_DIR="$HOME/.hermes/profiles/<profile>"
wc -c "$PROFILE_DIR"/memories/*.md
du -h "$PROFILE_DIR"/*.db
```

### 4. Check database integrity

```bash
for db in state.db memory_store.db; do
  sqlite3 -readonly "$PROFILE_DIR/$db" 'PRAGMA quick_check;'
done
```

### 5. Locate config without printing secrets

```bash
find "$HOME/.hermes" -maxdepth 6 \( -name config.yaml -o -name .env \) -exec ls -l {} \;
```

A `.env` that is readable by other users is a finding. Report the path and mode only.

### 6. Check config shape before rotating keys

These shapes crash Hermes at startup even when the key is valid:

| Field | Wrong | Right |
|---|---|---|
| `model.fallback_model` | a string | a mapping with `provider` and `model` |
| `fallback_providers` | a list of strings | a list of mappings with `provider` and `model` |
| `custom_providers` | a mapping | the list shape your Hermes version expects |

See `references/fallback-providers-dict-shape.md` and `references/provider-config-shape-vs-key-validity.md`.

## Verification

- Every expected profile is listed.
- `quick_check` prints `ok` for each database.
- `hermes doctor` reports no structural errors.
- No secret value appears in the output.

## Pitfalls

- `~/.hermes` can resolve into the active profile's own home. Run `realpath ~/.hermes` before comparing two copies of a file. See `references/profile-layout.md`.
- `-wal` files grow with activity and are checkpointed by SQLite. A large one is not corruption by itself.
- The layout can change between Hermes versions. Record `hermes --version` with the results.
