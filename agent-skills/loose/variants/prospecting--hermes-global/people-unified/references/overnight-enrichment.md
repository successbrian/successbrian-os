# Overnight Enrichment Pipeline

## Purpose
Starts at 3am daily. Pre-vets top 350 Edina prospects so the 6am/9am send has fully researched, scored, and validated leads.

## Script
`scripts/overnight-enrichment.py` in the oliabo-edina profile.

## What It Does (per person)

1. **Holehe** — validates email across 121 services. Sets `holehe_status = 'valid'` or `'invalid'`.
2. **Maigret** — finds social profiles. Stores in `social_profiles` table.
3. **SearXNG** — web search for news/mentions. Stores URLs in `urls` table.
4. **Score adjustment** — dynamic score update with +15 health pro, +20 MLM, +5 per platform. Cap at 89 unless elite.

## Cron
- Schedule: `0 3 * * *`
- Profile: `oliabo-edina`
- Run as: `no_agent` script
