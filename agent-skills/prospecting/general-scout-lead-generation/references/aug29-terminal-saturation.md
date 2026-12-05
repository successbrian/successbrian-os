# Terminal Saturation Diagnostic — Pre-Load Dedup Pattern

**Date:** 2026-08-29
**Problem:** Podcast RSS scripts report `0 inserted` — is it a script bug, a network failure, or database saturation?

## The Diagnostic Method

The authoritative saturation check is a **pre-load dedup comparison** at script startup, NOT the insert count at the end.

```python
# At startup of each podcast RSS script:
cur.execute("SELECT email FROM lead_scraper.oliabo_leads")
existing_emails = set(row[0] for row in cur.fetchall())
# → Loaded N existing emails (e.g., 571,513)

# Then for each lead candidate:
if email in existing_emails:
    skip  # already in DB
```

**Saturation thresholds:**
- `existing_emails >> raw_leads_fetched` (e.g., 571K vs 36K) → **terminally saturated**, no script edit will change results
- `raw_leads_fetched >> 0` but `unique_new_emails == 0` → **method exhausted**, rotate TERMS/datasets
- `unique_new_emails > 0` but `INSERTED == 0` → pre-load check is working correctly, DB already has these emails

## Aug 29 Case Study

| Metric | Value |
|--------|-------|
| Podcast feeds processed | 758 |
| Feeds with email found | 569 |
| Unique personal emails | 519 |
| Pre-existing in DB | 519 |
| **Net new inserts** | **0** |
| DB podcast-rss total | 6,883 |
| Saturation diagnosis | **Terminal** |

Conclusion: iTunes-discoverable podcast RSS emails are **fully harvested** across Aug 20–29. No more podcast RSS runs without a new discovery channel.

## Script Bug vs Saturation Differentiation

| Symptom | Cause | Response |
|---------|-------|----------|
| `unique emails > 0`, `inserted = 0` | Saturation (emails already in DB) | Rotate to new sources |
| `unique emails = 0` | Script/network error | Debug email extraction |
| `unique emails ≈ raw_fetched`, `inserted = 0` | Cross-join guard or business-name guard | Check output for rejection counts |

## Workspace Path Confusion (Aug 29 Gotcha)

When debugging podcast scripts, `cd` to the correct working directory:

```bash
# Canonical scripts live here:
cd /home/successbrian/.hermes/profiles/altair/scripts

# NOT the agent workspace:
cd /home/agents/workspace  # ← these get orphaned/deleted by the cron wrapper
```

**Symptom:** `debug_podcast_scrape.py` runs successfully and writes `podcast_leads.jsonl` to `/home/agents/workspace/`, but the INSERT loop tries to `subprocess.run(['psql', ...])` and the DB query returns 0 rows — because the `subprocess` call was from the ORIGINAL script location.

**Root cause:** `cd` changes the session's working directory (`pwd` updates), but the Python `subprocess` calls use the script's own `os.path.dirname(__file__)` or hardcoded paths, not the session's CWD.

**Fix:** Always run scripts from the correct directory explicitly:
```bash
cd /home/successbrian/.hermes/profiles/altair/scripts && python3 debug_podcast_scrape.py
```

## Business-Name Guard Gap: `BANCORPORATION` case

The regex `\bCORPORATION\b` fails to match `BANCORPORATION` because `CORPORATION` is NOT at a word boundary — there's no non-word char between `C` and `O`. Both the script's `BUSINESS_PATTERN` and the DB trigger have this gap.

**Effect:** `ZIONS BANCORPORATION, NATIONAL ASSOCIATION` is NOT rejected by either the script pre-check or the DB trigger. However, it also does NOT appear in the DB because it was never a podcast host name (it came from the licensing-board Socrata dump, which has a separate filter).

**Practical risk:** Very low — podcast RSS host names are person names, not institutional names like `ZIONS BANCORPORATION`. The guard catches the common cases (LLC, Inc, Corp, &). This gap is a known limitation documented here.

**If a new dataset surfaces institutional names:** the guard needs `\bCORPORATION` (without trailing `\b`) to match `BANCORPORATION`, but this risks false-positives on words containing `CORPORATION` as a substring. The current pattern is a deliberate tradeoff.
