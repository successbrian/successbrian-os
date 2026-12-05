# Sep 4 Afternoon Run — Date-Refresh Technique & Hybrid Sourcing

## Problem: date filters decay daily

GitHub Search API parameter `created:>YYYY-MM-DD` in
`/tmp/fresh_credit_scout.py` becomes stale fast. The morning run (Sep 4, ~14:30)
used `created:>2026-08-10`–`created:>2026-08-15`. By the afternoon (~20:43),
re-running the **same** script returned **0 new prospects** — every email
extracted was already present in `people.people`/`people.emails` (9,020 prior
credit-scout rows at session start).

## Root cause

GitHub Search's `created:` window overlaps fully with earlier cron passes once
repos age beyond ~3 days. Repos created in the first week of August were
exhausted by the bank cycle #45–#50 runs (Aug 14–26). Re-mining the same window
is pure redundant I/O.

## Fix: daily date refresh

Bump every `created:>` date to **1–2 days before the current run date**.

```python
from datetime import datetime, timedelta
CUTOFF_DATE = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
# Build queries: f'salon booking app created:>{CUTOFF_DATE}'
```

For Sep 4 afternoon: `created:>2026-09-02` to `created:>2026-09-03`. This caught
repos pushed in the last 48h that no prior cron had harvested.

### Rule of thumb

> If a fresh-mining run yields 0 candidates after the DB dedup check
> (`email_exists()` returns true for all), **the date filter is stale**. Refresh
> the `created:>` threshold first — don't add new queries or clone more repos
> until you do.

## Quality filter gap: institutional .org domains

HN script (`credit_scout_hn.py`) `is_good_email()` rejects corporate domains
(yahoo, outlook, etc.) but **does not block institutional `.org` domains**.
Sep 4 HN run inserted `clay.mcleod@stjude.org` — St. Jude Children's Research
Hospital is a non-profit research institute, not a business owner.

**Action:** maintain an `INSTITUTIONAL_ORG` blocklist:
```
stjude.org, mayoclinic.org, cancer.gov, cdc.gov, nih.gov,
who.int, unicef.org, redcross.org, salvationarmy.org
```

## Hybrid sourcing validated (Sep 4, 20:43–20:46 CDT)

When HN comment search is saturated (35% of 89 candidates were DB duplicates per
`business-credit-scout-cycle-aug27-hn-sweep`), supplement with GitHub fresh SMB
repo mining. The two sources are complementary:

| Source | Query method | Hits → valid | New inserted |
|--------|-------------|--------------|--------------|
| HN Algolia comments | `"email me at"` (6 phrases) | 22+3+2+3+1+9 = 38 comments | 3 |
| GitHub Search | `created:>2026-09-02` SMB verticals | 44 valid emails | 5 |
| **Combined** | — | — | **8** |

Inserted IDs: 288616469–288616473 (GitHub), 288616517–288616519 (HN).

## New verticals tested Sep 4 (freshened queries)

Added beyond the original 10:
- `restaurant pos created:>2026-09-03`
- `inventory management system created:>2026-09-03`
- `laundry management system created:>2026-09-02`
- `fitness studio booking created:>2026-09-02`
- `repair shop management created:>2026-09-02`

Result: 4/5 new prospects came from repair-shop, laundry, and clinic verticals.
