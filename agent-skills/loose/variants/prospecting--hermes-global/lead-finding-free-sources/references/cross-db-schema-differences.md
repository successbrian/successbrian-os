# Cross-DB Schema Reference — ecosystem_central vs people_unified

## Key Schema Differences (Confirmed Jul 12, 2026)

### `ecosystem_central.lead_scraper.oliabo_leads`
| Column | Type | Notes |
|--------|------|-------|
| `location_city` | VARCHAR | **NOT `city`** — always use `location_city` |
| `location_state` | VARCHAR | **NOT `state`** — always use `location_state` |
| `email` | VARCHAR | Contains `'email_needed'` placeholder — filter with `email LIKE '%@%' AND email != 'email_needed'` |

### `people_unified.people`
| Column | Notes |
|--------|-------|
| `primary_email` | **NOT `email`** |
| `city` | Direct column |
| `state` | Direct column |

### `people.pipelines`
**NO `source` column** — source lives on `people.people`, not pipeline entry.
Status check constraint: `suspect, prospect, customer, downline, upline, crossline, closed_won, closed_lost, dormant, never_approached`
