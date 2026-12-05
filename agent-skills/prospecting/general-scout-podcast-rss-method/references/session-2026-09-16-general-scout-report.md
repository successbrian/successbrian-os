---
title: General Scout Session Report — Sep 16 2026
author: altair
date: 2026-09-16

## Term Pool Exhaustion
- 2396+ unique podcast-niche terms have been used across all scripts in both `/home/successbrian/scripts` and `/home/successbrian/.hermes/profiles/altair/scripts`
- Fresh term verification must scan BOTH directories; scanning one alone causes re-runs of exhausted niches
- AST-based term extraction recommended for precise TERMS list extraction
- Zero collisions vs used-term pool is the verification standard

## Socrata Source Status
- Socrata catalog discovery endpoint (data.socrata.com/api/catalog/v1) is exhausted — all 408 searches returned 404 or 0 qualifying datasets
- Per-domain /api/views.json endpoint alive but exhausted — 0 datasets passed email+person-name column validation
- For next General Scout cron, skip Socrata entirely; pivot to unverified methods if needed

## Guard Pattern Summary
- BUSINESS_NAME_RE: catches LLC/INC/CORP/LTD/LLP + org keywords + show-title keywords (PODCAST/CAST/RADIO/FREQUENCY) + org-location keywords
- _is_person_name(): 2+ tokens, no digits, no all-caps tokens >2 chars, reject leading articles
- _valid_email(): role-prefix local-part blocklist + BAD_EMAIL_HOST_DOMAINS (domain-suffix matching) + BAD_TLDS
- Dedup guards: unique (full_name, email) + cross-join (email mapped to different full_name)
- DB trigger: lead_scraper.guard_oliabo_leads_insert enforces business-name guard at INSERT time

## DB Connection Best Practice
- Open fresh PostgreSQL connection per batch to avoid idle-connection death (~45s timeout)
- See skill general-scout-podcast-rss-db-connection for details

## Term Rotation Strategy
- Use fresh, non-overlapping terms per run
- Maintain used-term pool by scanning both script directories
- Prefer <profession/person> podcast pattern over bare nouns
- High-yield niches: trades, health, local services, crafts (low residual ~4%)
- Low-yield niches: team sports, brand-heavy shows (~40% residual)

## Recent Session Metrics
- 30 fresh service-trade niches used (batch3 script)
- 139 iTunes searches, 139 feeds fetched
- 329 emails extracted
- 0 business-name rejects at script level
- 179 GS leads inserted in last 4h (from concurrent full 102-term run)
- Dedup confirmed: 0 unexpected new rows in last 10 min

## Recommendations for Next Run
- Start with fresh term verification against full used-pool (both directories)
- Consider pivoting from Socrata to other lead sources
- Prefer solo-maker/healthcare/trade niches over team/brand niches
- Plan for post-insert cleanup of residual show-title names
- Verify DB connection freshness if run duration exceeds 45s
"""