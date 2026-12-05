# MSV Enrichment Per-Record Fingerprint Randomization (Aug 29, 2026)

## Problem
Shared browser context across 8 records in a batch caused identical fingerprints (UA, viewport, locale, timezone, cookies) across all concurrent requests. Cloudflare detected this as bot behavior: "Same fingerprint, rapid sequential requests = bot."

## Evidence
- Workers 4, 5, 6 showed highest Cloudflare block rates during high concurrency
- 19 Cloudflare blocks per 10 minutes across 6 workers before fix
- Blocks showed as "Attention Required" or "Just a moment" in page title
- Blocked records were reset and retried, causing cooldown delays

## Solution
Create fresh browser context **per record** with randomized fingerprint:
```python
# Per-record randomized fingerprint (inside process_record)
ua = random.choice(USER_AGENTS)
vp = random.choice(VIEWPORTS)
locale = random.choice(["en-US", "en-GB", "en-CA"])
timezone = random.choice(["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles"])

ctx = await browser.new_context(
    user_agent=ua,
    viewport=vp,
    device_scale_factor=random.choice([1, 1.25, 1.5]),
    locale=locale,
    timezone_id=timezone,
)
await ctx.add_init_script(STEALTH_SCRIPT)
```

## Key Randomization Factors
1. **User Agent**: Rotate through 5+ real browser UA strings
2. **Viewport**: Multiple common screen sizes (1920x1080, 1366x768, 1440x900, 1536x864)
3. **Locale**: en-US, en-GB, en-CA (affects date/number formatting)
4. **Timezone**: 4 major US timezones (affects JS Date behavior)
5. **Device Scale Factor**: 1, 1.25, 1.5 (simulates different screen densities)

## Impact
- **Zero Cloudflare blocks in 60 minutes** post-implementation (vs 19/10min before)
- Eliminated cooldown delays from blocked records
- Normalized worker throughput spread (top 4 workers within 20%)
- Enabled sustained high concurrency without triggering bot defenses

## Verification
- Check logs for "Cloudflare blocked" messages: should be 0
- Monitor per-worker rates: should converge within 20-30%
- Verify fingerprint diversity: different UA/viewport/context ID per record in logs