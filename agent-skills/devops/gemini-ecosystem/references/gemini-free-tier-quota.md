# Gemini Free-Tier Quota — Verified (Aug 2026)

## The correction
The gemini-ecosystem skill historically claimed "Regular text: Unlimited, rate-limited per model" and a table of "~RPM 10-15". Both are wrong for the current free tier. Verified live from a 429.

## Actual 429 response (gemini-3.5-flash, free tier)
```json
{
  "error": {
    "code": 429,
    "message": "You exceeded your current quota... Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 20, model: gemini-3.5-flash. Please retry in 46s.",
    "status": "RESOURCE_EXHAUSTED",
    "details": [{
      "@type": "type.googleapis.com/google.rpc.QuotaFailure",
      "violations": [{
        "quotaMetric": "generativelanguage.googleapis.com/generate_content_free_tier_requests",
        "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
        "quotaDimensions": { "location": "global", "model": "gemini-3.5-flash" },
        "quotaValue": "20"
      }]
    }]
  }
}
```

Key facts:
- `quotaValue: "20"` + `quotaId: ...PerDay...` = **20 requests per DAY** per project per model.
- NOT per-minute, NOT unlimited. The "Please retry in ~46s" is a secondary per-minute bucket; the binding cap is the daily 20.

## Consequence
A token-bucket worker paced at 12 RPM exhausted the day's 20 free requests in ~2 minutes, then 429-looped. 2.48M pending tasks ÷ 20/day ≈ 340 years. The free tier is unusable for bulk enrichment.

## Technique: read the real quota (never trust docs)
1. POST to `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}`.
2. On 429, parse `error.details[].violations[]` for `quotaMetric`, `quotaId` (PerDay vs PerMinute = the unit), `quotaValue`.
3. Set the sustained worker rate well UNDER `quotaValue` / window, and account for ALL fleet consumers sharing the same key + model.

## Pacing (free tier)
- Token bucket starts EMPTY (`tokens = 0.0`), refills at `rpm/60` per sec — no startup burst, so you never spike past the cap.
- On 429: re-queue the task (status→pending) + back off 60s; never mark `done` with an error payload.
- Split the shared daily budget statically across consumers, or use a shared Redis token bucket for fleet-wide correctness.
