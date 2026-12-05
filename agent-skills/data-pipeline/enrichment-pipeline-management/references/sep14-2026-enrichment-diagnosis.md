# Sep 14 2026 — Enrichment Pipeline Diagnosis

## Context
User reported: enriched numbers need to be growing daily (hourly if possible) with super high quality; everything scraped and recorded properly.

Diagnosis performed Sep 14 04:55 CDT via ecosystem_central Postgres queries.

## What Zero Enrichment Throughput Actually Looks Like (Sep 14)

Zero enrichment throughput does NOT mean no data is being recorded. Raw/scraped data was growing while enrichment remained stalled.

### Raw Recording (GROWING)
- oliabo_leads: 1,088,858 records, 601,887 emails, 519,625 phones, last active Sep 11 12:59 (3 days stale), growth STALLED
- oliabo_edina_leads: 415,110 records, 414,254 emails, 95 phones, last active Sep 9 (5 days stale), growth STALLED
- people_discovery: 2,155,409 records, growing ~16K/day, all raw status, no email/phone columns, NOW active
- outreach.queue: 32,850 records, 1,062 SENT, 31,241 PENDING, last active Sep 13
- msv_spotchecks: live at Sep 14 05:00, all 36 scrapers healthy, collecting 2,862 emails/day, 5,028 persons/day

### Enrichment (STALLED)
- oliabo_leads full contacts (email+phone): 63,114 out of 1,088,858 (5.8%)
- oliabo_edina phones: 95 out of 414,254 emails (0.02%)
- oliabo_leads last_processed_by: EMPTY on all records
- oliabo_leads status distribution: 1,066,677 "new" (98%)
- outreach.queue send rate: 1,062 sent / 32,850 pending (3.3%)
- people_unified table: Does NOT exist
- raw_dump_enrichment_queue: 64 pending, last Aug 23 (21 days stale)

### Key Finding
All 36 scraper services are healthy (confirmed via msv_spotchecks). Scrapers are collecting 2,862 emails/day and 5,028 persons/day. But the enrichment pipeline that converts raw to verified to contactable is invisible or dead.

## DeepSeek Balance Nuance (Sep 14)
- DeepSeek balance was -$0.35 (negative)
- Previously considered expected, never an issue, but on Sep 14 it was actively blocking enrichment
- Updated rule: DeepSeek negative is expected UNLESS throughput=0 AND balance<0, then it IS a blocker
- Top-up: platform.deepseek.com/account (manual only)

## Immediate Actions Identified
1. Diagnose oliabo_leads stall — last record Sep 11 12:59, 3 days zero growth despite healthy scrapers
2. Enrich oliabo_leads: 538K emails missing phones (601K emails - 63K full contacts)
3. Start outreach.queue processing — 31K pending emails need sends
4. Create people_unified or confirm canonical contact table
5. Restart telegram_router — 1,506 undelivered outbox messages
6. Diagnose DeepSeek balance block on enrichment workers

## Data Locations (Confirmed)
- Emails stored in: lead_scraper.emails (20, 4 verified), lead_scraper.oliabo_leads (601,887), lead_scraper.oliabo_edina_leads (414,254), outreach.queue (32,850)
- Phones stored in: lead_scraper.oliabo_leads (519,625), lead_scraper.oliabo_edina_leads (95)
- Full contacts: lead_scraper.oliabo_leads (63,114 with both email AND phone)
- NPI data: lead_scraper.npi_cache (100K+, with fetch_status), lead_scraper.nppes_endpoints (DIRECT emails)
- Raw enrichment: public.raw_dump_enrichment_queue (64 pending)
- People vendor enrichment: public.people_vendor_enrichment (0 records — empty)