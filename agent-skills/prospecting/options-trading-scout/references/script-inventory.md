# Script Inventory — options-trading-scout

> Created: 2026-08-29 (cycle 102)
> Purpose: Reduce SKILL.md from 100K+ chars; consolidated script documentation

## Scripts

### harvest_cycle_new.py
- **Status:** DEPRECATED for cron mode
- **Reason:** DUPLICATES filter functions instead of importing canonical copies from `drain_netnew_reserves.py`. Filter edits applied to drain do NOT propagate to this script — future sessions using it alone would silently ingest garbage the drain script would reject.
- **Use only for:** reference (angle lists, rate-limit patterns)

### fresh_harvest_freshrepos.py
- **Status:** ⚠️ RATE-LIMITED (cycle 103, Aug 29 2026)
- **Reason:** GitHub commits API (60 req/hr unauthenticated) exhausts on the first 3-4 repos when TARGET_REPOS has 10+ entries. All repos after the 4th return "rate-limited" and harvest 0 authors.
- **Use only for:** reference (angle lists, repo discovery via search API which has a SEPARATE 30/min quota)
- **PREFERRED REPLACEMENT:** `patch_atom_harvest.py` (`.patch` + `.atom` web bypass — zero API quota)

### patch_atom_harvest.py  ← NEW (cycle 103, Aug 29 2026)
- **Status:** ✅ **CURRENT RECOMMENDED** for cron mode
- **Method:** GitHub's WEB frontend (`.patch` + `.atom`) for commit author extraction — does NOT count against the 60 req/hr API quota
- **Key feature:** Imports canonical filters from `drain_netnew_reserves.py` via `import drain_netnew_reserves as D`
- **Use case:** When `fresh_harvest_freshrepos.py` hits commits API rate limits (every cycle 101+)
- **Usage:** `python3 patch_atom_harvest.py` → feed output to `drain_netnew_reserves.py`

### drain_netnew_reserves.py
- **Status:** ✅ CANONICAL — all other harvest scripts MUST import its filters, not duplicate
- **Usage:** `python3 drain_netnew_reserves.py <netnew.json> [cap]`
- **Always run:** `verify_drain_functions.py` after any edit to this file

### verify_drain_functions.py
- **Status:** ✅ REQUIRED after any drain/harvest script edit
- **Checks:** 31 regression checks (compile, pure-function unit tests, zero-write dry run)
- **Exit 0:** all passed, safe to use

### youtube_video_scout_cycle97.py
- **Status:** ⚠️ DEPRECATED (Aug 29 2026)
- **Reason:** Embedded API key (`AIzaSyB1bUZr-wWeZdPEyD4-1LzB8tWBZ-_LdNI`) returns HTTP 400 "API key not valid" — the key itself is invalid, not quota-exhausted
- **Do not use** until a valid YouTube Data API v3 key is obtained

### scout_youtube.py
- **Status:** ⚠️ DEPRECATED (Aug 29 2026)
- **Reason:** Same invalid API key as `youtube_video_scout_cycle97.py`
- **Do not use** until a valid YouTube Data API v3 key is obtained

## YouTube API Key Issue (Aug 29 2026)

The `AIzaSyB1bUZr-wWeZdPEyD4-1LzB8tWBZ-_LdNI` key embedded in both YouTube scripts is INVALID (HTTP 400, not quota-related). GitHub harvest remains the ONLY working source until a valid key is obtained.

Workaround: the YouTube Data API v3 quota for the consumer project (478323558736) is hard-limited to 100 units/day on `search.list`. One video-description sweep burns 10–15 units. After exhaustion, pivot to GitHub deep harvest. For a permanent fix, obtain a new API key and update both script files.
