# Provider fallback schema pitfall (May 2026)

## Symptom
Provider-specific `hermes chat --provider <name>` crashed with:

`AttributeError: 'str' object has no attribute 'get'`

from `_ensure_runtime_credentials` while fallback resolution ran.

## Root cause
`fallback_providers` was authored as a list of plain strings, e.g.:

```yaml
fallback_providers:
  - ollama-cloud
  - openrouter
```

In affected builds, fallback processing expects dict entries and calls `.get(...)` on each item.

## Fix
Normalize to dict entries with both provider and model:

```yaml
fallback_providers:
  - provider: ollama-cloud
    model: glm-5.1
  - provider: openrouter
    model: deepseek/deepseek-v4-flash:free
  - provider: mistral
    model: mistral-small-latest
  - provider: openai-codex
    model: gpt-5.3-codex
```

Keep `model.fallback_model` as a dict too for compatibility:

```yaml
model:
  fallback_model:
    provider: ollama-cloud
    model: glm-5.1
```

## Validation sequence
1. `hermes gateway restart --profile chief`
2. `hermes fallback list --profile chief` (must print structured chain)
3. `hermes chat -q 'reply exactly OK' --quiet` multiple times
4. Optional provider smoke tests:
   - `--provider nous -m deepseek/deepseek-v4-flash`
   - `--provider ollama-cloud -m glm-5.1`
   - `--provider openrouter -m deepseek/deepseek-v4-flash:free`

## Related operational note
`hermes auth remove custom:groq 1` suppresses re-seeding from config for that credential source; direct key removal from disk still requires editing `.env`/`config.yaml`.
