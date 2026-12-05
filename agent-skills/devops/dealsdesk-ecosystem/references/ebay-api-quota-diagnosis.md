# DealsDesk eBay API Daily-Quota Diagnosis (Aug 18, 2026)

When DealsDesk stops finding deals, the FIRST thing to check is eBay API quota exhaustion — not the agent, not the DB.

## Symptom signature

- Journal: hundreds of `Rate limited — will retry next cycle` lines (observed 442 in 48h), starting at a sharp timestamp (13:05).
- Cycle summary: `New: 0 | Total hits: 0 | Scanned: 23` — normal runs show `Total hits: 29`.
- Manual API probe with a FRESH token also returns 429 → key-level throttle, not agent bug:
  ```
  HTTP 429
  {"errors":[{"errorId":2001,"domain":"ACCESS","category":"REQUEST","message":"Too many requests.","longMessage":"The request limit has been reached for the resource."}]}
  ```

## Root cause

eBay Browse API **daily quota exhausted** (errorId 2001). Not a code bug, not a token problem — the OAuth token refreshes fine (`expires_in 7200`). Multiple scripts share the same key from `/home/unified_people_pipeline/secrets/ebay_prod.json`: dealsdesk_agent.py, ebay_price_monitor.py, listing_activity_monitor.py, ebay_lookup.py, typo sniper scripts. Any of them burning the daily quota starves DealsDesk.

## Recovery

- Quota resets **midnight PT** (~2:00am CDT). Auto-recovery expected; escalate only if 429 persists past ~2:30am CDT.
- `/home/dealsdesk/scripts/typo_sniper_retry.py 120` is a quota-reset retry wrapper: polls the API every 45s, runs the full typo sniper pipeline the moment the API is available again. If it's running (`ps aux | grep typo_sniper_retry`), recovery is handled.
- The 429 handler in dealsdesk_agent.py (line ~1988) just logs + sleeps 3s and returns empty — so the agent keeps cycling with zero yield until reset. No crash, no recovery action needed on the agent side.

## Manual probe recipe (30s)

```python
# 1) get fresh token from ebay_prod.json (client_id/app_id, client_secret/cert_id)
# 2) GET https://api.ebay.com/buy/browse/v1/item_summary/search?q=<kw>&limit=3
#    with Bearer token + X-EBAY-C-MARKETPLACE-ID: EBAY_US
# 3) 200 = API healthy (agent issue elsewhere); 429 errorId 2001 = quota exhausted
```

## Prevention question (open)

Burning the whole daily quota by 1pm is new behavior (5 clean days prior). Candidate mitigations: throttle to ~2 req/s, cache refresh calls, reduce per-cycle keyword volume (37 keywords × limit=5 + sold comps per cycle is heavy). Whether to implement throttling is a Brian decision — flag as priority=3 question when observed.
