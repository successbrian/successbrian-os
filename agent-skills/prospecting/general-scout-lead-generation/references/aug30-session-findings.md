# Aug 30 2026 Session Findings

## Podcast RSS Run — Aug 30 Morning

**Script:** `general_scout_podcast_scrape_0821.py` — canonical working script (NOT `general_scout_podcast_fixed_0828.py`, which does not exist)

**Run details:**
- 20 TERMS × ~21 iTunes results = 419 podcasts searched
- Feeds with email: 55 | Unique personal emails: 43
- Business-name rejected: 10 | New leads INSERTED: 0 (all 43 emails already in DB)
- **Aug 30 new podcast-rss inserts (cumulative):** 296 (includes test run at 08:49 + full run at 08:51)
- All Aug 30 podcast-rss emails: personal domains only (gmail, yahoo, outlook, etc.)

**Key confirmation:** `New leads INSERTED: 0` in the full 08:51 run means all 43 unique emails found were already in the DB — the 296 cumulative today came from the earlier test run (08:49, 1 lead) plus other runs earlier in the morning.

## Licensing Board Run — Aug 30 Morning

**Script:** `general_scout_licensing_discovery_0828.py` — ran successfully at 08:45, completed in 5 seconds
- 9 datasets (VT, IL, NJ, TX, NOLA STR)
- 2,224 unique emails fetched → 0 new inserts (all already existed from Aug 26-29 runs)
- Total licensing-board: 527,582 accumulated leads

**Checkpoint behavior confirmed:** The script clears its checkpoint file (`gs_licensing_discovery_0828_checkpoint.json`) after a successful run. When the file doesn't exist after a run, it means the run completed fully and cleared it.

## Critical Script Path Correction (2026-08-30)

The skill has historically referenced `general_scout_podcast_fixed_0828.py` as the recommended script. **This file does not exist.** The canonical working script is `general_scout_podcast_scrape_0821.py`. The "fixed" filename was an artifact of documentation that got ahead of reality.

**Verified existing scripts in `/home/successbrian/scripts/`:**
- `general_scout_podcast_scrape_0821.py` ← USE THIS ONE
- `general_scout_podcast_scrape_test.py` (test copy with 1-term TERMS)
- `test_podcast_single.py` (minimal test, 1-term)
- `general_scout_licensing_discovery_0828.py` ← licensing board, works
- `general_scout_licensing_str_scrape_0826.py` ← licensing board, works

**Non-existent (do not reference):**
- `general_scout_podcast_fixed_0828.py` — does not exist
- `general_scout_licensing_combined.py` — may not exist
- `general_scout_licensing_str_scrape_0826_fixed.py` — may not exist

## Daily Lead Totals (Aug 30)

| source | today's new inserts |
|--------|-------------------|
| npi_api | 1,140 |
| general-scout:podcast-rss | 296 |
| TX Workers Comp MMI Doctors | 273 |
| TX CACFP Centers (various) | ~78 |
| All others | ~18 |
| **TOTAL** | **~1,805** |

## Afternoon Runs — Aug 30 (18:48+)

After the morning sessions, a **DB trigger bug fix** (word-boundary regex) unlocked
previously-rejected person names, and a **new Socrata discovery** found TX School
Nutrition + Summer Meal datasets.

| source | method | new inserts | notes |
|--------|--------|-------------|-------|
| general-scout:licensing-board | combined script (re-run) | 11 | person names previously blocked by trigger bug (Vincent, Princess, Incarnato, MPCC) |
| general-scout:licensing-board | 0826 base script (re-run) | 296 | TX Notary + OR Notary + NOLA STR/NSTR |
| general-scout:podcast-rss | 0830_fresh script (blocklist) | 0 | 62 unique emails, all already in DB — saturated |
| general-scout:tx-ed-contacts | new TX ed contacts script | 3,041 | TX School Nutrition + Summer Meal, Run 1 (2025/2026 program years) |
| general-scout:tx-ed-contacts | new TX ed contacts script | 986 | Run 2 (2022/2023/2024 program years — unique contacts) |
| **Afternoon subtotal** | | **4,334** |

**Total Aug 30 (morning + afternoon): ~1,805 + 4,334 = ~6,139**

## TX Ed Contacts Discovery (new method, Aug 30)
Discovered via Socrata `api.views?limit=1000` on `data.texas.gov` — found 9 datasets
with person-name + email columns. All name fields are PERSON names (firstname +
lastname). Zero business-name leaks verified with word-anchored regex.
See skill: `general-scout-tx-ed-contacts`.

## DB Trigger Fix (Aug 30)
`guard_oliabo_leads_insert` trigger was using bare substring regex (no word boundaries),
rejecting person names like "Vincent"→INC, "MPCC"→PC, "Princess"→INC.
Fixed to use PostgreSQL `\m`/`\M` POSIX word anchors with flat keyword ordering.
Verified live: "ACME Corporation LLC" → rejected, "Jamell Vincent" → accepted.
See `references/db-trigger-word-boundary-fix.md`.

## oliabo_leads Current State (Aug 30)

| Metric | Value |
|--------|-------|
| Total leads | ~1.03M |
| Podcast-rss accumulated | 8,746 |
| Licensing-board accumulated | 527,582 |
| New podcast-rss today | 296 |
| New licensing-board today | 0 |

## Verified Script Execution Pattern

When running podcast RSS script in background:
1. Start with `terminal(background=true)` — Hermes tracks the PID
2. Use `process(wait, timeout=N)` to wait for completion
3. Script completes in ~4-5 minutes for 20 terms
4. `INSERTED: 0` in output means dedup hit (emails already in DB), NOT a script failure
