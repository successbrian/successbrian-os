# Gemini API Error-Code Cheatsheet

Verified Aug 26 2026 while diagnosing a broken fleet key. Use this to triage a
Gemini `generateContent` failure in seconds without guessing.

## Distinguish the four failure classes

| Response | Meaning | Fix |
|---|---|---|
| `403 API_KEY_SERVICE_BLOCKED` (reason `API_KEY_SERVICE_BLOCKED`) | Key is VALID but restricted to a DIFFERENT Google API. Classic cause: a YouTube key was pasted over the Gemini key — both start `AIzaSy…`, same length. | Check what the key actually belongs to; use a real Gemini key. |
| `400 "API key not valid"` | Dead / expired / revoked key. | Get a fresh key. |
| `404 "model … is no longer available"` or `"not found for API version v1beta"` | Key is VALID (auth passed); the MODEL is deprecated. | Retry with `gemini-3.5-flash` or `gemini-3.6-flash`. |
| `429 "exceeded your current quota"` | Daily free-tier limit (20 req/day/model), OR the Google Search grounding tool quota — grounding exhausts INDEPENDENTLY of the model bucket. | Probe with a bare 1-token prompt (no grounding) to tell which bucket is exhausted. |

## Key facts (free tier, Aug 2026)

- Only `-flash` models respond: `gemini-3.6-flash`, `gemini-3.5-flash`,
  `gemini-flash-latest`. "Pro" models (`gemini-2.5-pro`, `gemini-3-pro`) are
  deprecated / not-found on the free tier.
- `gemini-2.5-flash` and `gemini-2.0-flash` are deprecated (404 for new users).
- Google Search grounding is sent via `tools: [{"googleSearch": {}}]` and returns
  its own 429 when the monthly grounding quota is gone — while the bare model
  still serves 200. Always test bare-vs-grounded to isolate which quota you hit.
- `ListModels` (`/v1beta/models`) is frequently API-key-blocked (403) even when
  `generateContent` works — do NOT use ListModels as a key-validity probe; use a
  bare 1-token `generateContent` instead.
