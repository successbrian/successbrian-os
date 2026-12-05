# grade_infra_local.py — SearXNG URL Fix

## The Bug

The `searxng_search()` function in `grade_infra_local.py` was hardcoded to query SearXNG on Node Zero:

```python
url = f"http://100.118.196.66:8888/search?q={q}&format=json"
```

Node Zero (Gamma, 100.118.196.67) has SSH blocked by design. The SearXNG at `100.118.196.66:8888` may or may not be reachable — but it's the wrong target regardless. As of Aug 2026, SearXNG runs **locally on K11 Alpha** via `searxng-native.service`.

## The Fix (Applied Aug 6, 2026)

```python
url = f"http://127.0.0.1:8888/search?q={q}&format=json"
```

## Impact

When SearXNG was unreachable, the grader fell back to `mkt = price × 1.4`, producing less accurate market value estimates. With the local SearXNG, the grader gets real eBay/retail price data for better discount calculations.

## Verification

```bash
# Confirm SearXNG is running locally
curl -s http://127.0.0.1:8888/search?q=test

# Confirm the script is patched
grep "127.0.0.1:8888" /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py

# Confirm no remaining Node Zero references
grep "100.118.196.66:8888" /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
# Should return nothing
```

## Broader Pattern

Any script still referencing `100.118.196.66` for SearXNG should be updated to `127.0.0.1:8888`. The `searxng-native.service` runs on K11 Alpha and serves all local consumers.

```bash
# Find all scripts with old Node Zero SearXNG references
grep -rn "100.118.196.66:8888" /home/successbrian/.hermes/ /home/dealsdesk/ 2>/dev/null | grep -v ".pyc" | grep -v "cron/output/"
```
