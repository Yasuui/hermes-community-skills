# Google AI Pro OAuth Quota Pitfall

**Date:** 2026-05-19
**Trigger:** User with Google AI Pro subscription hit "quota exhausted" after 1 prompt via `google-gemini-cli` provider.

## The Problem

`hermes auth add google-gemini-cli` authenticates against Google's **Cloud Code / Code Assist** endpoint (`cloudcode-pa://google`), which has its own low per-minute quota (~60-100 req/day on free tier). This is a **completely separate quota bucket** from the AI Pro subscription's 1,500 requests/day.

The log evidence:
```
provider=google-gemini-cli model=gemini-3-flash-preview
HTTP 429: Gemini quota exhausted (You have exhausted your capacity on this model.
Your quota will reset after 16s.). Check /gquota for remaining daily requests.
```

## Three Separate Google Quota Buckets

| Endpoint | Auth Method | Quota | Access Path |
|----------|-------------|-------|-------------|
| **Cloud Code Assist** (`cloudcode-pa://google`) | OAuth (google-gemini-cli) | ~60-100 req/day (per-minute limits) | `hermes auth add google-gemini-cli` |
| **Generativelanguage API** (`generativelanguage.googleapis.com`) | API key (`AIzaSy...`) | AI Pro = 1,500 RPD; Free = 15 RPM | `GOOGLE_API_KEY` in .env + custom provider |
| **Vertex AI** (`aiplatform.googleapis.com`) | Service account / ADC | Uses GCP billing credits | Vertex proxy setup |

**AI Pro subscription's 1,500 RPD only applies to the `generativelanguage.googleapis.com` endpoint with a proper API key.** The Code Assist endpoint does NOT inherit AI Pro quotas.

## Fix Options

### Option A: Use API key with generativelanguage endpoint (recommended for AI Pro rates)

1. Get an API key from https://aistudio.google.com/apikey
2. Add to `.env`:
   ```bash
   echo "GOOGLE_API_KEY=AIzaSy..." >> ~/.hermes/profiles/chief/.env
   echo "GEMINI_API_KEY=AIzaSy..." >> ~/.hermes/profiles/chief/.env
   ```
3. Add as custom provider:
   ```bash
   hermes config set custom_providers.google-ai-studio.base_url "https://generativelanguage.googleapis.com/v1beta/openai"
   hermes config set custom_providers.google-ai-studio.api_key "AIzaSy..."
   hermes config set custom_providers.google-ai-studio.transport "openai_chat"
   ```
4. Switch to it:
   ```bash
   hermes config set model.provider google-ai-studio
   hermes config set model.default gemini-3-flash-preview
   hermes config set model.base_url ""
   ```
5. Restart gateway

### Option B: Route Gemini through OpenRouter

Use `google/gemini-3-flash-preview` via OpenRouter. Separate rate pool, no additional auth needed beyond existing OPENROUTER_API_KEY.

### Option C: Use Code Assist but accept its limits

The `google-gemini-cli` provider works — it just has much lower quotas than AI Pro. Fine for light use or auxiliary tasks (vision, compression, session_search).

## Diagnostic Commands

```bash
# Check auth status
hermes auth status google-gemini-cli

# Check actual quota
hermes chat -q "/gquota" --quiet

# Find the real error in logs
grep -i "RESOURCE_EXHAUSTED\|quota\|429\|gemini.*error" ~/.hermes/profiles/chief/logs/agent.log | tail -10

# List all Google credentials
hermes auth list | grep -A2 google
```

## Key Lesson

**"Google AI Pro" and "google-gemini-cli" are not the same thing.** The OAuth flow in Hermes connects to Code Assist, not the Generativelanguage API where AI Pro quotas live. To use your AI Pro 1,500 RPD, you need the API key path (Option A above), not the OAuth path.
