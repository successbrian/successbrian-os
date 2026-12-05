---
name: api-rate-limit-backoff
description: Handle 429 with Retry-After and proper backoff.
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# API Rate Limit Backoff with Retry-After Handling

## Trigger
When you encounter HTTP 429 (Too Many Requests) from an API and the current backoff strategy is too short (e.g., fixed 3 seconds) or does not respect the `Retry-After` header, leading to repeated rate limiting, potential IP blocking, or unnecessary resource consumption.

## Application in Business Credit Scout (Sep 2026)
This pattern is critically important in the business credit scout discovery scripts (`discover_clone*.py`) which make GitHub API calls to find owner-operator SMB repos. GitHub enforces strict rate limits (5000 requests/hour for authenticated, 60/hour for unauthenticated). The discovery scripts use:
- Proper `Retry-After` header handling when 429 occurs
- Exponential backoff with jitter to prevent thundering herd
- Request spacing (time.sleep(7) between vertical queries) to stay under rate limits
- User-Agent rotation and Accept headers for API compatibility
Without this pattern, the discovery process would fail repeatedly due to GitHub's rate limiting, preventing the identification of fresh owner-operator repos in untapped verticals.

## Background
Many APIs return a `Retry-After` header with HTTP 429 responses indicating how long the client should wait before making another request. Ignoring this header and using a fixed short backoff can exacerbate rate limiting issues. Proper handling involves:
1. Checking for the `Retry-After` header.
2. Using its value if present (with a reasonable cap to avoid excessively long delays).
3. Falling back to a predefined backoff duration if the header is absent.
4. Logging at an appropriate level (e.g., WARNING) to highlight when backoff is occurring.

## Steps
1. **Locate the API request handling code** where HTTP 429 is caught.
2. **Patch the exception handler** for `HTTPError` with code 429:
   - Extract the `Retry-After` header from the response.
   - If the header is present and contains a numeric value, use that value (in seconds) as the sleep duration, capped at a maximum (e.g., 300 seconds).
   - If the header is absent or non-numeric, use a fixed backoff duration (e.g., 15 seconds).
   - Log a warning message indicating the backoff duration and whether `Retry-After` was used.
   - Sleep for the calculated duration.
3. **Ensure the log level is appropriate** (e.g., `WARNING` instead of `INFO`) to make backoff events visible in logs without being too noisy.
4. **Remove any legacy short fixed backoff** (e.g., `time.sleep(3)`) that does not respect `Retry-After`.

## Example Patch
Before:
```python
except urllib.error.HTTPError as e:
    if e.code == 429:
        LOG.info("Rate limited — will retry next cycle")
        time.sleep(3)
    else:
        LOG.debug("eBay HTTP %s for '%s': %s", e.code, keyword, e.reason[:80])
```

After:
```python
except urllib.error.HTTPError as e:
    if e.code == 429:
        retry_after = e.headers.get("Retry-After")
        if retry_after and retry_after.isdigit():
            sleep_s = min(int(retry_after), 300)
            LOG.warning("Rate limited — backing off %ds (Retry-After: %s)", sleep_s, retry_after)
        else:
            sleep_s = 15
            LOG.warning("Rate limited — backing off %ds (no Retry-After header)", sleep_s)
        time.sleep(sleep_s)
    else:
        LOG.debug("eBay HTTP %s for '%s': %s", e.code, keyword, e.reason[:80])
```

## Pitfalls
- **Ignoring `Retry-After`**: Can lead to repeated 429s, IP blocking, or violating API terms of service.
- **Too short a backoff**: Fixed short intervals (e.g., 3s) may not be sufficient if the API enforces a longer cool-down period, causing a thundering herd of requests.
- **Too long a backoff**: Without using `Retry-After`, a fixed long backoff (e.g., 60s) might be unnecessarily conservative, reducing throughput when the API could be used sooner.
- **Logging at wrong level**: Using `INFO` for every backoff can flood logs; `WARNING` is more appropriate for exceptional events like rate limiting.
- **Not capping the backoff**: If `Retry-After` returns an excessively large value (e.g., due to a misconfigured server), sleeping for too long can halt progress. Cap it at a reasonable maximum (e.g., 300 seconds).
- **eBay quota exhaustion (errorId 2001) is a PLANNED DAILY CONSTRAINT, not a stall.** eBay Browse API quota resets at 00:00 Pacific daily. The ecosystem burns through it in ~8-12 hours, then 12 hours of API drought is expected. Treating quota exhaustion as a failure → unnecessary restarts, backoff loops, and false critical alerts. **Fix:** When errorId 2001 appears, wait for 00:00 PT reset. Use PicClick (same eBay data, no API calls) or Playwright browser navigation as fallback during the 12h post-quota window. See `references/ebay-quota-constraint.md`.
- **eBay 401 masking quota exhaustion.** When BOTH 401 (errorId 1001) and 429 appear simultaneously, root cause is NOT credential revocation — it's daily quota exhaustion combined with OAuth token expiry (2hr lifetime) during extended retry cycles. Test credentials live first: `curl POST /identity/v1/oauth2/token` → 200 means credentials are fine. See `references/ebay-quota-constraint.md`.

## Reference: GitHub API Partial Recovery (Sep 19 2026)

When the GitHub API rate limit shows 0/60 at session start, it may **partially recover** before the reset timestamp. On Sep 19 2026, the limit recovered from 0/60 to 8/60 within ~30 minutes. Check the rate limit again before fully pivoting to Direct Clone — you may regain enough calls for 5-8 API checks.

**Verification pattern:**
```bash
curl -s "https://api.github.com/rate_limit" -o /tmp/rate.json
python3 /tmp/check_rate.py  # or inline parse
```

## Reference: eBay Quota-As-Constraint Pattern

The eBay Browse API daily quota is a planned constraint the ecosystem designs around, not a failure mode:

| Block | Duration (PT) | Action |
|-------|--------------|--------|
| **Collection Phase** | 00:00 to 12:00 | Burn eBay API quota on high-margin categories |
| **Alternative Sourcing** | 12:00 to 00:00 | PicClick, Playwright browsing, Craigslist, pallet liquidation |

When 429 with errorId 2001 appears:
1. Confirm it's quota (errorId 2001), not auth (errorId 1001)
2. Wait for 00:00 PT reset — do NOT restart the agent
3. If agent is in `hrtimer_nanosleep` (no logs, zero output, NOT quota exhaustion): that's a backoff sleep stall — kill PID and restart
4. During 12h post-quota window: PicClick + browser fallback produce the same eBay data without API calls

## Verification
1. **Code inspection**:
   - Confirm the old log message (`"Rate limited — will retry next cycle"`) is removed.
   - Confirm the new logic includes `Retry-After` header check, conditional sleep, and warning log.
2. **Service restart**:
   - Restart the affected service to load the patched code.
   - Observe logs to verify that backoff warnings appear with appropriate durations when 429 occurs.
3. **API response check** (if possible):
   - Use a manual curl or script to request the API and inspect the 429 response for `Retry-After` header.
   - Ensure the backoff duration aligns with the header value (when present) or the fallback.
4. **Monitoring**:
   - After deployment, check that the service recovers from rate limiting without manual intervention.
   - Ensure that legitimate requests are not being blocked due to excessive backoff.

## References
- [HTTP 429 Too Many Requests - MDN](https://developer.mozilla.org/en-US/docs/HTTP/Status/429)
- [API Rate Limiting Best Practices](https://www.apilayer.com/blog/api-rate-limiting-best-practices/)
- `references/ebay-quota-constraint.md` — eBay daily quota as planned constraint: 00:00 PT reset, 12h collection window, 12h alternative sourcing (PicClick + Playwright)

## Notes
This pattern is applicable to any client making HTTP requests to rate-limited APIs (e.g., eBay, Twitter, GitHub). Always consult the API documentation for specific rate limit policies and header names.

### eBay Quota-As-Constraint Rule (Brian confirmed, Sep 4 2026)
The eBay Browse API daily quota is a PLANNED CONSTRAINT. When 429 with errorId 2001 appears: wait for 00:00 PT reset. During the 12h post-quota window, use PicClick (same eBay data, zero API cost) or Playwright browser navigation as fallback. Do NOT treat as a stall requiring gateway restart. See `references/ebay-quota-constraint.md`.