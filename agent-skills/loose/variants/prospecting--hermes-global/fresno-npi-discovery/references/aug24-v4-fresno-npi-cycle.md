# Aug 24, 2026 — Fresno NPI Discovery Cycle v4

## Summary
- **64 NPI edge taxonomy leads** discovered and inserted into `people_unified.people`
- **5 web-based LinkedIn leads** discovered via `web_search` TOOL `site:linkedin.com` queries
- **69 total new leads** this cycle
- Pipeline total: **835,594** (was 831,493 before this cycle)

## Discovery Sources

### NPI Registry API (64 new)
- 87 unique edge taxonomies × 6 cities × 2 skip pages = 1,044 API calls
- 4,072 providers fetched, 64 new after cross-source dedup
- Dedup loaded: 16,282 existing NPI numbers + 20,165 name+city fingerprints
- 55 of 64 (86%) have phone numbers from NPI LOCATION addresses

### Direct Web Discovery (5 new)
- `web_search` TOOL `site:linkedin.com` queries found these real Fresno-area professionals:
  1. **Brittany Mihall, LCSW** — Licensed Clinical Social Worker, Fresno, CA
  2. **Johanna Torres, LCSW** — Licensed Mental Health Clinician, Metropolitan Fresno
  3. **Joseline Corona, MSW, LCSW** — Social Worker at Adventist Health
  4. **Brooke Stansfield** — Massage Therapist, Fresno State alumna, Mariposa
  5. **Rita Ravenna (Trozzolo), NBC-HWC, CHWC, MCWC** — Director of Health Coaching

- These are **name-only leads** (no emails extractable from JS-rendered LinkedIn). Inserted with `status='pending'` for Meghan's people-scout enrichment pipeline.
- LinkedIn profile URLs stored in `extra_data.notes` for follow-up

## Technical Changes from v3

### Problem: CTE scope across multiple statements
v3 used `WITH ins AS (INSERT INTO people.people ... RETURNING id)` then tried to reference `ins` in a separate `INSERT INTO people.pipelines` statement. PostgreSQL CTEs are statement-scoped only.

**Fix:** Use staging table (`_fn_stage` UNLOGGED TABLE) + NPI-matching JOIN for subsequent inserts. Use `extra_data->>'source_detail'` to tag batch inserts.

### Problem: Large VALUES batch causes server connection timeout
v3 built a 4,030-row VALUES string (~1MB) and passed it via `psql -c`. PostgreSQL terminated the connection.

**Fix:** Batch inserts of 500, write SQL to file, execute with `psql -f` (no arg-length limit). Save candidates to JSON backup before inserting.

### Improvement: Parallel API execution
v3 used sequential API calls (0.3s delay × 714 calls = ~322s).
v4 uses ThreadPoolExecutor(max_workers=8), reducing to ~41s — 7.8x speedup.

## Cron-Mode Source Status (Fresno)

| Source | Status | Notes |
|--------|--------|-------|
| NPI Registry API | ✅ Working | Edge taxonomies still yielding, but 98.5% dup rate |
| web_search TOOL | ⚠️ Limited | 60-70% Wikipedia noise; 50-call/turn guardrail |
| SearXNG | ❌ Blocked | Tirith blocks raw IP + plain HTTP |
| MLM locators (Arbonne, doTERRA, Norwex, Herbalife) | ❌ Blocked | All return 403, 404, or JS-rendered |
| Church directories | ⚠️ Mixed | Individual staff pages sometimes work (FCC); bulk directories JS-rendered |
| LinkedIn profiles | ❌ JS-rendered | curl returns empty; only web_search TOOL snippets have data |
| Zocdoc/Healthgrades | ⚠️ Mixed | Company pages only (no individual contact info) |
| BBB | ❌ Broken | Returns "Page not found" |

## A2A Hub
- URL: `http://100.118.196.66:18087/`
- Status: ✅ Reachable from cron mode
- Method: `message/send` to `meghan-alpha` from `oliabo-fresno`
- Response: `{"sent": true, "delivery": "queue"}`

## Pipeline Saturation Trend
| Cycle | Date | Edge Taxonomies | New Leads | Dup Rate |
|-------|------|-----------------|-----------|----------|
| v3 (Aug 22 night) | Aug 22 | 78 | 4,042 | ~82.7% |
| v2 (Aug 22 evening) | Aug 22 | 108 | 731 | ~82.7% |
| v4 (current) | Aug 24 | 87 | 64 | ~98.5% |

**Conclusion:** NPI edge taxonomy discovery is approaching full saturation. Yield dropped from 4,042 (Aug 22) to 64 (Aug 24) despite similar taxonomy counts. Pivot to enrichment (Meghan's people-scout) for name-only web leads, or direct institution staff page discovery for new name+email leads.
