# Sep 4, 2026 Cron Run — General Scout Lead Generation

## Overview
Scheduled cron execution of General Scout lead generation on 2026-09-04 (~14:44–14:52 CDT). Three scripts executed sequentially.

## Results Summary

| Method | Script | Raw Leads Fetched | After Dedup | **New Inserted** |
|--------|--------|-------------------|-------------|------------------|
| Podcast RSS | `general_scout_podcast_scrape_0821.py` | 37 unique emails | 37 → all duplicates | **0** |
| Licensing Boards | `general_scout_licensing_combined.py` | 36,051 | 8 new emails | **4** |
| STR/Notary Registries | `general_scout_licensing_str_scrape_0826_fixed.py` | 420,143 unique | all duplicates | **0** |

**Total new leads inserted this run: 4** (source: `general-scout:licensing-board`)

---

## Detailed Breakdown

### 1. Podcast RSS (`general-scout:podcast-rss`)
- **Script:** `scripts/general_scout_podcast_scrape_0821.py` (canonical, patched in-place with blocklist approach)
- **Niches searched:** 83 deep-division terms (aviation, maritime, trade skills, earthy handicraft, food growing, outdoor activities, animal-related, personal art forms, unusual niches, health/medical, tech/creative, exotic, highly personal)
- **iTunes podcasts checked:** 654
- **Feeds with email found:** 173
- **Business-name poison guard** (2026-08-27): 69 rows rejected (LLC|INC|CORP|CO|P.C.|& patterns)
- **Brand-name poison guard** (2026-09-03): 81 rows rejected (podcast titles, handles, brand names)
- **Unique personal emails identified:** 37
- **New leads INSERTED:** 0 (all 37 qualified person-leads with real personal emails already existed)
- **Dedup guard verification:** Both (a) `unique(full_name, email)` and (b) cross-join guard confirmed operational — no duplicates inserted
- **Signal:** Source exhausted for current term pool — rotate to fresh deep-cut niches

### 2. Licensing Boards Combined (`general-scout:licensing-board`)
- **Script:** `scripts/general_scout_licensing_combined.py` (optimized, 22 datasets, ROWS_PER_PAGE=50000, business-name guard, gov-domain filter)
- **Datasets queried:** 22 Socrata datasets (Montgomery County MD contracts/construction/nonprofit, NJ certified-byzip/outofstate/SAVI, TX DIR Coop, NOLA DBE, Austin SBE, Chicago Veteran, DE Wastewater 8 classes, DE Awarded Vendor, TX HHSC Daycare, VT Childcare, TX PUCT Utilities)
- **Raw leads fetched:** 36,051 (after business-name + role-prefix + gov-domain guards)
- **After email dedup (vs 590,324 existing emails):** 8 new leads
- **New leads INSERTED:** 4
- **Source tag:** `general-scout:licensing-board`
- **Note:** 4 inserts indicates residual productivity in the combined dataset pool despite near-exhaustion

### 3. STR/Notary Registries (`general-scout:licensing-board`)
- **Script:** `scripts/general_scout_licensing_str_scrape_0826_fixed.py` (0826 base FIXED, ROWS_PER_PAGE=50000, business-name guard, dual-condition dedup)
- **Datasets queried:**
  - TX Notary Public Commissions: 514,767 raw leads (~92% with emails)
  - IL Asbestos Abatement Contractors: 10 raw leads
  - OR Notary Public Directory: 162 raw leads
  - NOLA Non-Commercial STR Licenses: 1,135 raw leads
  - NOLA STR Permit Applications: 33,419 raw leads (~35% with emails)
- **Unique valid emails identified:** 420,143 (in-memory dedup across datasets)
- **New leads INSERTED:** 0 (all emails already in database from prior runs)
- **Signal:** Texas Notary well fully drained; all STR/notary datasets exhausted

---

## Database State (Post-Run)

| Metric | Value |
|--------|-------|
| Total leads in `oliabo_leads` | 1,058,412 |
| `general-scout:podcast-rss` source leads | 10,780 |
| `general-scout:licensing-board` source leads | 528,861 (+4 this run) |
| Business-name rejections (podcast) | 69 |
| Brand-name rejections (podcast) | 81 |
| Database trigger `trg_guard_oliabo_leads_insert` | Verified operational — enforces both dedup guards + business-name guard at INSERT time |

---

## Key Signals for Future Runs

1. **Podcast RSS exhausted at current filter** — 0 new inserts despite 37 unique personal emails = signal to rotate niche terms. The 83-term pool from this run is fully harvested. Next run should use fresh deep-cut terms (67 identified via dual-directory scanner with zero collisions).

2. **Licensing-board combined script residual yield** — 4 inserts from 36K raw leads shows the combined dataset pool still has marginal productivity. However, the STR script (420K unique emails, 0 inserts) confirms the major email-bearing wells (TX Notary, DE wastewater, NJ SAVI, NOLA STR/DBE, Montgomery vendoremail) are fully drained.

3. **Both primary methods approaching terminal exhaustion** — Combined yield now in single-digits per run. Fresh niche discovery (podcast) and new Socrata dataset expansion (licensing) required for sustained growth.

4. **Dedup guards working correctly** — Dual-condition `NOT EXISTS` (email + full_name+email) + cross-join guard (email mapped to different name) + business-name trigger all verified operational. 0 duplicates inserted despite 420K+ unique emails processed.

5. **Next action for podcast RSS:** Run with the 67 fresh deep-cut terms identified by the dual-directory scanner (see `sep04-2026-cron-run.md` in session findings for term list: rare trades, niche restoration, specialized farming, animal husbandry, rare medical, ultra-niche creative).

6. **Next action for licensing-board:** New Socrata dataset discovery via catalog API keyword matrix (`daycare contact email`, `licensed professional email`, `vendor directory email`, etc.) or geographic expansion beyond TX/IL/OR/NOLA.

---

## Verification Commands
```bash
# Check source distribution
PGPASSWORD=your-password-here psql -h localhost -U successbrian -d ecosystem_central -c "
SELECT source, COUNT(*) as cnt FROM lead_scraper.oliabo_leads 
WHERE source LIKE 'general-scout%' GROUP BY source ORDER BY cnt DESC;"

# Verify trigger
PGPASSWORD=your-password-here psql -h localhost -U successbrian -d ecosystem_central -c "
SELECT pg_get_functiondef('lead_scraper.guard_oliabo_leads_insert()'::regprocedure);"
```