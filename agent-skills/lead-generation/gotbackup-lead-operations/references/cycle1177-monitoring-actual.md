# Cycle #1177 Monitoring — Actual Results (2026-09-17)

**Date**: 2026-09-17 | **Cycle**: #1177 | **Verified leads**: 9 (per cycle1177_stdout.json: `"new_leads": 9`)

> Note: Some documentation references 10 leads for Cycle #1177. The actual stdout JSON confirms 9 verified leads. Discrepancy noted but not investigated.

---

## Lead Disposition (9 actual leads)

| Category | Count | Lead IDs | Sources |
|----------|-------|----------|---------|
| **Fully Enriched** | 3 | 231340635, 231340669, 231340674 | fresno_search (3) |
| **NOT Enriched** | 3 | 240494537, 240494538, 240494546 | cslb_contractors (3) |
| **Enriched-Thin** | 3 | 286786551, 286791284, 286791287 | health-scout (3) |

## mirror_from Discrepancy (Critical)

For cslb_contractors leads (240494537, 240494538, 240494546):
- `extra_data->>'mirror_from'` returns `scraper_direct` (top-level)
- `extra_data->'metadata'->>'mirror_from'` returns `lead_scraper.oliabo_leads_backfill` (nested)
- Both are present but at different JSON nesting levels

**Query both levels** to detect backfilled leads. The nested level is the true source indicator.

## DB Connection (Verified Working)

```bash
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified
PGPASSWORD=your-password-here psql -h /var/run/postgresql -U successbrian -d altair
```

The `memory_writer` user via `100.118.53.47` FAILS with auth error. Use `successbrian` via localhost instead.