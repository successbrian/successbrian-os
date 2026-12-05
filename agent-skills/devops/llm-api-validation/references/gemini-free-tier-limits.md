# Gemini Free Tier — Actual Limits

## CORRECTION (Aug 18-19 2026): the free tier is ~20 requests/DAY per model, NOT "10-15 RPM"

The Aug 10 "empirically measured" table below (6-15 requests before first 429/503) was
misread as a sustainable *per-minute* rate. The real binding constraint is **per-day**.

Definitive evidence — a live 429 response body this session:

```
"error": { "code": 429,
  "message": "Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.5-flash"
  "details": [{ "@type": "QuotaFailure", "violations": [{
      "quotaMetric": "generativelanguage.googleapis.com/generate_content_free_tier_requests",
      "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
      "quotaValue": "20" }] }]
}
```

`GenerateRequestsPerDayPerProjectPerModel-FreeTier` = 20 requests/day, per project, per model.

## Corrected facts

| Item | Truth |
|------|-------|
| Free tier budget | **20 requests/DAY per model** (not RPM, not "unlimited") |
| Per-model vs shared | Per-model. When 3.5-flash hit 20/day, 2.5-flash and 3.6-flash still returned 200 — separate buckets. |
| Rotation ceiling | 3 models × 20/day ≈ **60 requests/day total** (NOT ~25 RPM) |
| gemini-2.0-flash | Deprecated → 404 "use gemini-3.6-flash" |
| Implication | Free Gemini = tens of req/day. Useless for bulk backlogs. For bulk use Groq free tier (gpt-oss-20b / qwen3.6-27b = 1,000/day). |

## Old Aug 10 measurement (kept for reference — was BURST, not RPM)

| Model | Requests Before Limit | Limiter Type | Notes |
|-------|----------------------|-------------|-------|
| gemini-2.5-flash | 6 | 429 | was daily-quota partially consumed, not a clean RPM reading |
| gemini-3.6-flash | 7 | 429 | same |
| gemini-3.5-flash | 15 | 503 (overload) | 503 ≠ quota — model oversubscribed |

The Aug 10 test fired ~60 sequential requests and stopped at the first 429/503. That
reveals a small *burst* allowance, but the hard documented limit is the 20/day bucket.
Do NOT plan around "~10-15 RPM" — a 12 RPM worker will exhaust the entire daily quota in
under 2 minutes and 429-loop for the rest of the day (observed live: gemini_enrichment_worker).

## Still-valid facts (unchanged)

- **Thinking tokens**: 3.5 Flash generated ~172 thinking tokens for a trivial "hi" (94% overhead). Counts against token budget.
- **API key validation**: old keys silently go invalid ("API key not valid"). Always probe a key with a minimal request first: `curl -s ".../models/gemini-2.5-flash?key=$KEY"`.
- **503 vs 429**: 503 = model oversubscribed (not your quota). 429 with the PerDay quotaId = daily quota exhausted.
