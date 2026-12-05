# DealsDesk Agent Rate Limit Fix (Aug 30 2026)

## Problem
The DealsDesk agent was stuck in a tight loop of HTTP 429 responses from eBay Browse API, logging "Rate limited — will retry next cycle" and sleeping only 3 seconds between attempts. This exhausted the daily API quota quickly and prevented any useful work.

## Root Cause
The agent's exception handler for HTTP 429 did not respect the `Retry-After` header (which was absent in this case, indicating daily quota exhaustion) and used a fixed 3-second backoff, causing rapid repeated requests.

## Fix Applied
Patched `/home/dealsdesk/dealsdesk_agent.py` in the `ebay_search` function's HTTPError handler:

- Changed from fixed 3-second sleep to:
  - Check for `Retry-After` header
  - If present and numeric, sleep for that duration (capped at 300s)
  - If absent, sleep for 15 seconds
  - Log at WARNING level with details

See the diff in the skill's main notes for the exact patch.

## Verification
1. **Syntax check**: Patched file passes Python compilation.
2. **Import check**: Module loads without errors.
3. **Log observation**: After restarting the agent (systemctl restart dealsdesk-agent), logs show:
   ```
   [dealsdesk] Rate limited — backing off 15s (no Retry-After header)
   ```
   repeating every 15 seconds, indicating the fix is active.
4. **API test**: Direct calls to eBay API still return HTTP 429 (daily quota exhausted), confirming the backoff is working but the quota is the limiting factor.
5. **Service status**: Agent remains active and healthy in systemd.

## Next Steps
- Wait for eBay daily quota reset (likely at midnight Pacific time) to resume normal operations.
- Consider reducing the number of tracked items/keywords to lower per-cycle request volume once quota is restored.
- Monitor logs for any changes in API response (e.g., appearance of Retry-After header) to adjust backoff dynamically.

## References
- [API Rate Limit Backoff with Retry-After Handling](./SKILL.md)