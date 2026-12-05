# Cycle 57 — Pipeline Data Schema Migration (Jul 7, 2026 21:06 UTC)

## Finding

The `people_unified.public.oliabo_leads` table is now **empty (0 rows)**. All Chicago pipeline data is in `people_unified.lead_scraper.oliabo_leads`.

## Inventory Comparison

| Metric | Pre-Cycle 57 (Cycles 47–56) | Cycle 57 | Delta |
|--------|:--------------------------:|:--------:|:-----:|
| Table | `public.oliabo_leads` | `lead_scraper.oliabo_leads` | — |
| Total Chicago leads | 4,659 | 4,075 | −584 |
| With email | 86 | 0 | −86 |
| With phone | 4,573 | 4,003 | −570 |
| New this cycle | 0 | 0 | 0 |

## Query Correction

```bash
# BROKEN (hits empty table):
sudo -u postgres psql -d people_unified -c "SELECT ... FROM oliabo_leads WHERE city='chicago';"

# CORRECT (hits data table):
sudo -u postgres psql -d people_unified -c "SELECT ... FROM lead_scraper.oliabo_leads WHERE city='chicago';"
```

## City Normalization

The city normalization SQL in the skill already targets `lead_scraper.oliabo_leads`. In Cycle 57, 4,075 rows were updated (`Chicago` → `chicago`). Verify before running — if you update a table and get 0 rows affected, check you're targeting the right schema.

## Source Breakdown

| Source | Total | With Email |
|--------|:-----:|:----------:|
| `npi_drjerryzoom` | 4,003 | 0 |
| `drjerry_zoom_search` | 72 | 0 |

Both sources are NPI registry scrapes — phone-only data. Zero email addresses available.

## Impact

- The 86 email leads previously reported are no longer accessible from any currently-known table
- The total lead count dropped by 584 (4,659 → 4,075)
- All leads are phone-only — email outreach is impossible without new discovery sources
- Previously reported pipeline ceiling of "86 with-email leads" is invalidated
