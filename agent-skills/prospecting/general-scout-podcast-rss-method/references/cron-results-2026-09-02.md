# Cron Run 2026-09-02 — General Scout

**Status:** Partial success. Podcast RSS still yielding; Socrata exhausted across all known methods.

## Scripts run

| Script | Terms | Found | Inserted | Notes |
|---|---|---|---|---|
| `general_scout_podcast_fresh_0903c.py` | 76 | 499 | **22** | High-yield niche mix |
| `general_scout_podcast_scrape_0821.py` | 49 | 732 | **0** | All dups — term pool exhausted by 09/01 K/L/M |
| `general_scout_podcast_scrape_0830.py` | 50 | 938 | **16** | Construction/wellness/personal-care |
| `socrata_discover_and_ingest.py` | 9 catalog queries | 0 | **0** | **Catalog API endpoint returns 404** for every query |
| `targeted_socrata_discovery.py` | 408 searches (24 domains × 17 terms) | 4,080 candidates | **0** | 0 passed email+person-name column validation; all known |
| `quick_socrata_nola_tx.py` | 12 searches | 60+ candidates | **0** | All known |

**Total net inserts: 38 (22 from batch C + 16 from 0830 fresh).**

## Key findings

1. **Socrata catalog API endpoint is dead** — `https://data.socrata.com/api/catalog/v1` returns 404 for every query. The general Socrata discovery script is now non-functional. Fix would require either (a) finding the new catalog endpoint URL, or (b) retiring that script. Per-domain `/api/views.json` endpoint still works but finds 0 new person+email datasets across the 24 known domains.

2. **`general_scout_podcast_scrape_0821.py` is now a no-op** — 49 craft/hobby terms already covered by batches K/L/M (09/01). Re-running this script wastes ~4 min for 0 inserts. Always scan the live used-term pool before re-running older scripts.

3. **The `<profession> podcast` framing still works** — batch C yielded 22 inserts from niche-sports, aviation, maritime, insurance, construction, breeding, weather, food, hobbies. The 0903c script is a good template to clone for future batches.

## Recommended next-cron actions

- **Skip all Socrata scripts.** Catalog API is dead; per-domain search is exhausted.
- **Use `general_scout_podcast_fresh_0903c.py` as the template** for the next batch. Cloning from this template (not the older 0821/0830 scripts) ensures all the latest guard fixes are present (CDATA strip, STUDIOS? plural, pour stopword, etc.).
- **Pivot to unverified methods** if podcast RSS shows further yield decay: state licensing CSV exports, IRS PTIN roster, FCC amateur radio database, state bar directories. Verify before building — these are unproven.
- **Pre-run guard verification** on the cloned script via `/tmp/hermes-verify-gs-guards-*.py` pattern (see skill doc). The harness pitfall: `ns = {"__name__": "not_main"}` — never `"__main__"` or it re-runs the full scrape.

## DB state

- `lead_scraper.oliabo_leads` total: 1,052,434 (was 1,052,396 at start of this run)
- `general-scout:podcast-rss` total: 10,646 (was 10,608 at start)
- `general-scout:licensing-board` total: 528,685 (unchanged)
- Source distribution: licensing-board (50.3%), npi_api (8.2%), cslb_contractors (25.5%), general-scout:podcast-rss (1.0%), general-scout:licensing-board (50.3% of general-scout), other (~5%)
