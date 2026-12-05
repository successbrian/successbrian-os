---
name: python-api-pitfalls
description: Python API pitfalls - URL encoding and silent failures.
version: 1.0.1
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Python API Pitfalls

> Session born: Sep 18 2026 — BC Scout cycle hit two Python traps that silently produced wrong results.

## Pitfalls

### 1. urllib query parameters MUST be URL-encoded

Hacker News Algolia API (and most REST APIs) reject raw query strings containing spaces, quotes, or special characters. The error is `URL can't contain control characters` but the script continues running with **0 results** — no crash, no exception. Silent empty pool.

```python
import urllib.parse
# WRONG — fails silently
url = f"https://hn.algolia.com/api/v1/search?query={raw_query}&tags=story"
# RIGHT
encoded_q = urllib.parse.quote(raw_query)
url = f"https://hn.algolia.com/api/v1/search?query={encoded_q}&tags=story"
```

Detect by asserting `len(results) > 0` after every API call that returns a list. If zero, check the URL construction before assuming no data exists.

### 2. Empty string in list/set membership checks always returns True

When building dedup/skip lists in Python, NEVER include `''` (empty string). `'' in any_string` is always `True`, causing every item to be falsely rejected.

```python
# WRONG — skips everything
skip_names = ['GitHub', 'Gmail', '']  # '' matches all
if any(s in name for s in skip_names):
    skip = True  # Always True
# RIGHT — exclude empty strings explicitly
skip_names = ['GitHub', 'Gmail']
if any(s and s in name for s in skip_names):
    skip = True
```

Detect by logging rejected items with their match reason during development.

### 3. Silent API pagination

Some APIs return partial results without error indicators. Always check `has_more`/pagination tokens and verify total counts against expectations. If HN Algolia returns fewer results than expected, check for rate-limiting headers before assuming the dataset is complete.

### 4. f-string with dict literal containing string values — SyntaxError

When an f-string contains a dict literal where the **last value is a bare string** (not a variable or expression), Python's tokenizer misidentifies the closing `}` of the dict as the closing `"` of the f-string. The result is `SyntaxError: unterminated string literal` at the line with the f-string — not a runtime error, so it passes `python3 -c "import ast; ast.parse(...)"` only if checked explicitly.

```python
# WRONG — SyntaxError at the f-string line (Sep 19 General Scout session)
url = f"{BASE_URL}?{urllib.parse.urlencode({'query': term, 'tags': 'story', 'hitsPerPage': 20})}"
# FIX: assign the dict outside the f-string
params = {'query': term, 'tags': 'story', 'hitsPerPage': 20}
url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
```

The bug hides because `python3 script.py` may run other code before hitting the broken function, and `python3 -m py_compile` reports the error but other checks may not catch it. **Detect**: if a script's functions are defined but never called, verify syntax of each function individually with `ast.parse()` on the file before running.

## Verification

After any API-driven data collection cycle:
1. Assert result count > 0 with explicit error message
2. Cross-check DB state (if applicable) against expected inserts
3. Log all API errors with full response body for debugging

## Support Files

- `references/url-encoding-recipe.md` — Minimal working HN Algolia query with `urllib.parse.quote()`
- `scripts/verify-api-collection.py` — Verify DB inserts after API-driven collection (asserts count, no duplicates)
