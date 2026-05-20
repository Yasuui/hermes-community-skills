# Provider config shape vs key validity (May 2026)

## Why this matters
Provider onboarding can fail for two different reasons that look similar in chat:
1) bad or missing API key
2) structurally invalid Hermes config

The second case can produce runtime exceptions even when a provider key is valid.

## Observed failure pattern
- `hermes doctor` flags config-shape issues.
- `hermes chat -q ... --provider <x>` crashes before inference with:
  - `AttributeError: 'str' object has no attribute 'get'`
- Direct provider API probe to `/models` may still succeed for one provider (proving key is good).

## High-signal checks
1. Run `hermes doctor` and fix structural errors first.
2. Validate these fields in `config.yaml`:
   - `model.fallback_model` must be an object with fields (provider, model), not a string.
   - `custom_providers` must match the schema expected by current Hermes version.
3. Validate each key directly against provider `/models` endpoint to separate key errors from config errors.

## Triage sequence
1) Structure first (`hermes doctor`, config shape)
2) Key presence in active profile `.env`
3) Direct `/models` probe per provider
4) Retry `hermes chat -q ... --provider ...`

## Notes
- A masked/truncated key in `.env` (e.g., literal `...`) should be treated as invalid key material.
- Missing `GOOGLE_API_KEY` / `GEMINI_API_KEY` in active profile `.env` is a hard fail for Google API-key flow.
- If one provider validates (HTTP 200 on `/models`) but Hermes still crashes, prioritize config type-shape repair over key rotation.
