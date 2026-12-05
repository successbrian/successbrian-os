# Cycle #262 — MN+TN Wellness/MLM Crossover + Database Corrections

**Date:** 2026-08-10
**Leads deployed:** 8 (#2512-#2519)
**Total leads:** 875 → 883

## Deployment Summary

Opened the **NASHVILLE MLM CORRIDOR** — first combined MN+TN deployment mixing wellness business owners with active/ex-MLM distributors.

### MN Leads (5 from `oliabo_edina_leads` in `lead_scraper`)

| # | Name | Type | Location |
|---|------|------|----------|
| 2512 | Dr. Chris Bargmann | Chiropractor | Edina, MN |
| 2513 | Mike Chen | Wellness Studio Owner | Edina, MN |
| 2514 | Melissa Davis | Ex-Sipology Distributor | Minnetonka, MN |
| 2515 | Roger Sipology | Ex-Sipology Distributor | Minneapolis, MN |
| 2516 | Megan Johnson | Wellness Professional | Edina, MN |

### TN Leads (3 from `oliabo_leads` in `lead_scraper`)

| # | Name | Type | Location |
|---|------|------|----------|
| 2517 | Chris Mahoney | Fitness Coach | Nashville, TN |
| 2518 | Natalie Carter | doTERRA Advocate | Nashville, TN |
| 2519 | Kathy Haynes | Arbonne Consultant | Nashville, TN |

## Database Source Corrections (CRITICAL)

This cycle discovered several database errors in the skill's workflow queries:

### 1. `people_unified` database DOES NOT EXIST
The skill's workflow section references `psql -d people_unified` throughout. This database does not exist on K11-Alpha. The correct databases are:

| Incorrect Reference | Correct Database | Correct Table |
|---------------------|-----------------|---------------|
| `people_unified.public.lead` | `contact_management` | `public.leads` (JSONB data column, 9,035 HI leads — ALL Hawaii) |
| `people_unified.public.oliabo_leads` | `lead_scraper` | `public.oliabo_leads` (4,901 leads, flat schema with `full_name`, `email`, `address_city`, `address_state`, `taxonomy_description`) |
| `people_unified.public.oliabo_edina_leads` | `lead_scraper` | `public.oliabo_edina_leads` (105 leads, flat schema with `full_name`, `email`, `city`, `state`, `source`, `event_grade`) |

### 2. `contact_management.leads` — ALL HAWAII DATA
The 9,035 leads in `contact_management.leads` are ALL `state: "HI"`. There are ZERO FL real estate agents in this table. The FL real estate pipeline that drove 326 cities was sourced from web scraping of realtor directories, NOT from this database table.

### 3. FL Real Estate Source Migration Needed
The FL pipeline source used in cycles #186-#261 is not accessible via direct DB query. Previous cycles used web scraping to populate FL agent entries. This source needs re-establishment for FL pipeline to resume.

### 4. Database Permissions
- `contact_management.leads` — owned by `postgres`, requires `sudo -u postgres psql`
- `lead_scraper.oliabo_leads` — accessible as `successbrian` (bare `psql`)
- `lead_scraper.oliabo_edina_leads` — accessible as `successbrian` (bare `psql`)
- `intel_hub_prod.mlm_leads` — 4,482 Reddit leads, mostly unenriched (no real names/emails)

### 5. TN `oliabo_leads` — Fresh Pipeline Discovered
The `oliabo_leads` table in `lead_scraper` has 1,171 TN leads. Key query:
```sql
psql -d lead_scraper -c "SELECT id, full_name, address_city, address_state, email, source 
FROM oliabo_leads WHERE address_state = 'TN' AND email IS NOT NULL 
ORDER BY RANDOM() LIMIT 10;"
```
TN leads include MLM distributors (doTERRA, Arbonne, ItWorks), wellness coaches, and fitness professionals. This is a viable pipeline after MN wellness exhaustion.

## Competitive Intel

Visited gotbackup.com directly via browser:
- **75% total payout** — CAB 25%, Cycle 37%, Generations 25%, Rank Pools 9%, Leadership 4%
- **$9.97/mo** (6TB, 6 accounts)
- **2% Club:** 10 direct referrals → bonus pin
- **Parent:** GVO Inc., San Antonio TX (1-210-651-4487)
- **No direct MLM competitors** in cloud backup at comparable payout

## SearXNG Web Search Failures

All competitive-intel and lead-prospecting web searches returned irrelevant results:
- "gotbackup MLM" → Game of Thrones results
- "Florida real estate agents" → Wikipedia/VISIT FLORIDA
- "cloud backup MLM competitors" → iCloud, Claude, OneDrive

**All competitive intel and lead sourcing must use direct browser navigation or database queries.** Web search via SearXNG is non-functional for these query types.
