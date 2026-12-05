# Session 2026-09-06 Podcast RSS Confirmation

**Script:** `scripts/general_scout_podcast_scrape_0821.py` (August 21, 2026 original)  
**Database:** `ecosystem_central.lead_scraper.oliabo_leads`  
**Source tag:** `general-scout:podcast-rss`  
**Date:** 2026-09-06

## Execution Summary

| Metric | Value |
|---|---|
| Podcasts checked (iTunes Search API) | 2,603 |
| Feeds fetched & processed | 690 |
| Unique personal emails extracted | 579 |
| Business-name rows rejected (poison guard) | 52 |
| **New leads INSERTED** | **0** |
| Total runtime | ~35 minutes |

## Key Confirmation

**0 new leads inserted = correct and expected behavior.** All 579 unique personal emails were already present in the table (11,365 `general-scout:podcast-rss` leads existed prior to this run).

This confirms the **triple-lock dedup system** functions correctly across script versions:

1. **Script-level guard** (`_is_business_name()`): rejects org-name full_names
2. **SQL INSERT guard** (`NOT EXISTS` on email + `(full_name, email)`): PostgreSQL-level protection
3. **DB trigger** (`lead_scraper.guard_oliabo_leads_insert()`): final INSERT-time gate

## Script Version Note

The `general_scout_podcast_scrape_0821.py` script predates the intense guard-hardening period (2026-08-30–2026-09-06). Despite lacking later enhancements (CDATA stripping, `+`-delimiter fix, `pour` mid-name stopword, `CAMP|TOURS` org keywords, domain blocklist additions), it still produces correct results because **database-level guards enforce dedup regardless of script version**.

The script's `PERSONAL_DOMAINS` filter + `_is_business_name()` guard + DB trigger form a defense-in-depth triple lock.

**Do not circumvent the guards to force insertion** — 0 inserts means all qualified leads from these niches are already present.

## Verification Pattern Reminder

When `exec'ing a podcast script to test its guards, **always set `ns = {"__name__": "not_main"}`**.  
NEVER use `{"__name__": "__main__"}` — the latter re-runs the full scrape and re-inserts deleted rows.

```python
ns = {"__name__": "not_main"}  # ← ALWAYS use this
exec(compile(src, "/path/to/script.py", "exec"), ns)
```

## Consistent with Prior Sessions

- 2026-09-02 batch C2: 0 inserts from 47 fresh terms (all dups)
- 2026-09-03 batch D: 0 inserts from 50 fresh terms (all dups)
- 2026-08-31 batch I: 0 inserts confirmed as "correct behavior"
- **2026-09-06 (this run): 0 inserts confirmed correct**

## References

- `references/fresh49_terms_0830.md` — 49 terms, 2026-08-30 run
- `references/fresh49_terms_0831.md` — 49 terms, 2026-08-31 run
- `references/fresh21_terms_0831.md` — 21 terms, 2026-08-31 run, 49 inserts
- `references/fresh50_terms_0902i.md` — 50 terms, 2026-09-02 batch I, 29 clean leads
- `references/fresh76_terms_0903c.md` — 76 terms, 2026-09-02 batch C, 22 inserts
- `references/2026-09-03-podcast-rss-session-altair.md` — Altair session, 29 new leads inserted
- `scripts/verify_podcast_guard_logic.py` — guard logic verification
- `scripts/general_scout_podcast_fresh_sep05.py` — Sep 5 2026 fresh run (67 terms)