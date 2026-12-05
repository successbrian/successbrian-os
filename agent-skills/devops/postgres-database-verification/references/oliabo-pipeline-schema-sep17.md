# Oliabo Pipeline Schema Reference — Sep 17 2026

Verified column layouts for Oliabo pipeline tables in `ecosystem_central`.
**Critical**: These tables do NOT exist in `altair` or `leads_db` databases. Connect to `ecosystem_central` on `100.118.53.47:5432` (or `127.0.0.1:5432` for local).

## Connection
```bash
psql -h 100.118.53.47 -p 5432 -U successbrian -d ecosystem_central
# or local:
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central
# NEVER: psql -h /var/run/postgresql (socket fails — PGPORT=6432, no server there)
```

## `lead_scraper.oliabo_leads` (1,089,327 rows as of Sep 17)
Schema: `lead_scraper` — NOT `public`, NOT `lead_scraper.public`.

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| city | varchar | City of lead |
| full_name | varchar | Person name |
| email | varchar | Email (NULL for most) |
| phone | varchar | Phone (NULL for most) |
| location_city | varchar | Location city |
| location_state | varchar | Location state |
| source | varchar | Lead source |
| source_url | text | Source URL |
| notes | text | Notes |
| search_keywords | text | Keywords used for discovery |
| **status** | varchar | **Pipeline status** — NOT "stage". Values: new(1,067,146), invited(5,652), enriched(3,980), suspect(3,862), contactable(2,884), confirmed(366), interested(269), bad(234), email_needed(1,168), email_only(6), phone_only(1), pending(2,844), etc. **NO "closing" or "negotiation" or "appointment" statuses exist** |
| quality_score | integer | Quality score |
| metadata | jsonb | Extra data including city/state, campaign info |
| created_at | timestamp | Row creation |
| last_processed_by | text | Last processor |

### Key stats (Sep 17)
- Total: 1,089,327
- Email present: 680,721 (62.5%)
- Phone present: 551,109 (50.6%)
- Email AND phone: 145,435 (13.4%)
- Email + phone + address in metadata: **only 24** (0.002%)
- Zero contact fields: 2,879
- New leads in last 24h: 469 (100% email, 0% phone)
- Leads in closing-equivalent stages: **0** (no closing/negotiation/appointment statuses exist)
- DeepSeek API key: **INVALID** (auth fails, balance NEGATIVE)

### Address info
No dedicated address column. Check `metadata` JSONB: `metadata->>'address'`, `metadata->>'city'`, `metadata->>'state'`.

## `public.oliabo_pipelines` (10 rows)
Schema: `public` in ecosystem_central.

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| lead_id | integer | FK to oliabo_leads |
| sponsor_account_id | integer | Sponsor |
| enrolled_by_user_id | integer | Who enrolled |
| relationship_type | text | Type |
| product_sku | text | SKU (e.g., PRIMA-AUTOSHIP-110) |
| monthly_price | numeric | Monthly price |
| autoship_status | text | Autoship status |
| enrolled_at | timestamp | Enrollment date |
| **pipeline_stage** | text | **NOT "stage"** — only value seen: "closed_won" |
| notes | text | Notes |
| created_at | timestamp | |
| updated_at | timestamp | Last update |

### Key stats
- 10 total rows, ALL closed_won
- All PRIMA-AUTOSHIP-110 at $110/mo
- Enrolled: 2026-08-10, Updated: 2026-09-01 (no recent activity)
- Total MRR: $1,100 (lifetime, may not be active)

## Common Pitfalls
- **`stage` column doesn't exist** in oliabo_leads — use `status`
- **`pipeline_stage` not `stage`** in oliabo_pipelines
- **No `address` column** in oliabo_leads — use metadata JSONB
- **`followup_type` column doesn't exist** in oliabo_leads
- **`scheduled_at` column doesn't exist** in oliabo_leads
- **DrJerryZoom campaign**: 0 leads. "Zoom" keyword matches are unrelated CSLB contractors (Zoom Drain, Zoom Adu, etc.), NOT the DrJerryZoom MLM campaign.
- **DeepSeek**: API key authentication fails — NEGATIVE balance confirmed.
