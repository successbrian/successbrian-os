## Handling HTTP 429 Rate Limits (Added July 2026)

When Hermes cron jobs fail with HTTP 429 errors (upstream rate limiting):

**Detection pattern in cron output:**
- `RuntimeError: HTTP 429: Provider returned error` (KiloCode/Poolside)
- `Error code: 429 - 'Provider returned error'`
- `RateLimitError` or `usage_limit_exceeded`

**Common causes:**
1. Using free-tier providers (Poolside free models, KiloCode free tier) during high-activity hours
2. Too many concurrent jobs hitting the same provider
3. No fallback provider configured

**Fix patterns:**
1. **Short-term:** Switch to a different provider in config.yaml
   - DeepSeek → kilocode for free-tier overflow
   - Google Gemini (if credits available)
   - Groq (14.4K req/day free for DeepSeek)

2. **Long-term:** Add fallback providers to config
   ```yaml
   fallback_providers:
     - provider: groq
     - provider: deepseek
     - provider: gemini
   ```

3. **Budget-conscious:** Throttle cron jobs that don't need immediate execution
   - Change `*/30 * * * *` to `*/15 * * * *` for non-critical jobs
   - Prioritize by money impact (training, deals, prospecting > librarian checks)

**Lyra's response:** Log the rate limit to `altair.system_logs` with severity WARN, note which provider/job failed. Do NOT attempt auto-fix for rate limits (too complex, needs human judgment on cost vs. benefit).