# Fresno Metro Scout Cycle Report

## Event
**Dream Big Fresno** — Saturday, August 15, 2026
Speaker: Joe Morton (COO)
Territory: Fresno, Clovis, Madera, Visalia, Tulare, Hanford (75-mile radius)

## Lead Inventory (Jul 19, 2026)

| Source | Count | Email Coverage | Notes |
|--------|-------|----------------|-------|
| NPI Healthcare Providers | 3,465 | 0/3,465 | No emails in NPI API — phone numbers available |
| Total Fresno Metro Leads | 3,966 | 4/3,966 | Only 4 leads have verified emails |

## Email-Verified Fresno Leads (Highest Priority)

| Name | Email | Source | Score |
|------|-------|--------|-------|
| PATRICK BAFUMA | pbafuma53366@direct.garnethealth.org | NPI Healthcare | 55 |
| MUHAMMAD CHOUDHRY | tahir-yaqub@atwatermedical.e-mdsdirect.com | NPI Healthcare | 55 |
| ANINA BACON | abacon56098@direct.valleymed.org | NPI Healthcare | 55 |
| VY HA | vyt@boswell.emadirect.md | NPI Healthcare | 55 |

## Fresno Metro Cities Status

| City | Leads | Notes |
|------|-------|-------|
| Fresno | ? | Primary city |
| Clovis | ? | 75-mile radius |
| Madera | ? | 75-mile radius |
| Visalia | ? | 75-mile radius |
| Tulare | ? | 75-mile radius |
| Hanford | ? | 75-mile radius |

## Next Actions
1. Run phone enrichment on 3,465 NPI leads to discover emails
2. Scrape business websites for mailto links and contact forms
3. Use Instagram API on social handles to find business category + bio
4. Check for MLM/network marketing consultants via LinkedIn search

## Competitor Event Intelligence
Same-day competitor: Women's Wellness & Wealth Expo & Retreat (Atlanta, GA, Aug 15)
No conflict with Fresno - different markets entirely.

## Technical Notes
- Database: ecosystem_central, table: lead_scraper.oliabo_leads
- NPI API working with curl + --compressed (not urllib)
- TCP connection for memory_writer failed - used Unix socket
- Chamber directories blocked by JavaScript - skip