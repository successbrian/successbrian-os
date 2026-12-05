# Oliabo Leads Schema — Aug 31, 2026

## ⚠️ TWO Databases, TWO Tables

There are **two copies** of `lead_scraper.oliabo_leads` — they are **not identical**:

| | `ecosystem_central` | `people_unified` |
|-|---------------------|------------------|
| **Location** | `lead_scraper.oliabo_leads` | `lead_scraper.oliabo_leads` |
| **Time column** | `created_at` | `discovered_at` |
| **Live?** | ✅ YES (~55 leads/h) | ❌ DEAD since Aug 29 16:46 |
| **Has email col?** | yes (varchar) | yes (text) |
| **Has location_city/state?** | yes | no (city/state only) |
| **Trigger** | `trg_mirror_oliabo` (disabled) | none |

Always `\\d lead_scraper.oliabo_leads` against the correct DB before writing queries.

---

## Schema: `people_unified` copy (has `discovered_at`)

```sql
Table "lead_scraper.oliabo_leads"  (people_unified)
     Column       |           Type           | Nullable | Default
------------------+--------------------------+----------+---------
 id               | integer                  | not null |
 full_name        | text                     |          |
 email            | text                     |          |
 phone            | text                     |          |
 city             | text                     |          |
 state            | text                     |          |
 status           | text                     |          |  -- free-text: 'geo:edina_25mi', 'new', 'contacted'
 discovered_at    | timestamp with time zone |          |  -- NOT created_at
 source           | text                     |          |
 source_url       | text                     |          |
 notes            | text                     |          |
 last_processed_by| text                     |          |
Indexes: "oliabo_leads_pkey" PRIMARY KEY, btree (id)
```

## Schema: `ecosystem_central` copy (has `created_at`)

```sql
Table "lead_scraper.oliabo_leads"  (ecosystem_central)
     Column       |            Type             | Nullable | Default
------------------+----------------------------+----------+---------
 id               | integer                    | not null |
 city             | character varying(50)      |          |
 full_name        | character varying(255)     |          |
 email            | character varying(255)     |          |
 phone            | character varying(50)      |          |
 location_city    | character varying(100)     |          |  -- extra col
 location_state   | character varying(50)      |          |  -- extra col
 source           | character varying(255)     |          |
 source_url       | text                      |          |
 notes            | text                      |          |
 search_keywords  | text                      |          |  -- extra col
 status           | character varying(50)      |          | default 'new'
 quality_score    | integer                   |          |
 metadata         | jsonb                     |          |
 created_at       | timestamp without time zone|          | default now()  -- NOT discovered_at
 last_processed_by| text                      |          |
Triggers: trg_mirror_oliabo (DISABLED), trg_guard_oliabo_leads_insert
Indexes: pkey, idx_oliabo_leads_email, idx_oliabo_leads_fullname_email, idx_oliabo_leads_source
```

## Query Patterns

```sql
-- ✗ WRONG for people_unified (column doesn't exist there):
WHERE created_at > NOW() - INTERVAL '1 hour'

-- ✓ CORRECT: discovered_at in people_unified
WHERE discovered_at > NOW() - INTERVAL '1 hour'

-- ✓ CORRECT: created_at in ecosystem_central
WHERE created_at > NOW() - INTERVAL '1 hour'
```

## Current State (Aug 31)

| DB | leads_1h | leads_4h | leads_total | Notes |
|----|-----------|----------|-------------|-------|
| `ecosystem_central` | ~55 | ~220 | growing | LIVE city scouts |
| `people_unified` | 0 | 0 | 324,529 | DEAD — no new inserts since Aug 29 16:46 |

The `trg_mirror_oliabo` trigger on ecosystem_central is **DISABLED** — the two tables
are diverged and will not reconverge without manual action.
