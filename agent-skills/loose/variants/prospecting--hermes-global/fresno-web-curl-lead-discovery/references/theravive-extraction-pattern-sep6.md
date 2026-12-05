# Theravive.com Credential-Based Extraction Pattern — Sep 6, 2026

## Overview
Theravive.com is the **only source yielding novel leads** for Fresno metro when NPI, Wellness.com, Meetup, and FindYourTrainer are fully saturated. It serves static HTML with counselor/therapist names in format "First Last, CREDENTIAL".

## URL Pattern
```
https://www.theravive.com/cities/ca/{city}.aspx
```
Works for: fresno, clovis, madera, visalia, tulare, hanford

## Extraction Pattern (Verified Working)
```python
import re

url = f"https://www.theravive.com/cities/ca/{city.lower()}.aspx"
html = curl(url)

# Pattern: "First Last, CREDENTIAL" in angle brackets
creds = re.findall(r'>([A-Z][a-z]+ [A-Z][a-z]+),?\s*(LCSW|LPCC|LMFT|LMHC|LPC)<', html)

for name, cred in creds:
    parts = name.split()
    if len(parts) == 2:
        first, last = parts[0], parts[1]
        if is_valid_name(first, last):  # Strict validation required
            if check_novelty(first, last, city):
                insert_lead(first, last, city, f'counselor ({cred})', 
                           source='web_theravive',
                           extra={'credential': cred})
```

## Validation Requirements
**MUST apply strict filtering:**
1. Exactly 2 words (First Last)
2. Both capitalized, alphabetic (hyphen/apostrophe OK)
3. Last name NOT in credential suffixes: `md, dc, dds, dmd, phd, rn, lcsw, lmft, lpc, rdn, ldn, cdn, cns, dpt, otr, cota, slp, llc, inc, corp, pts, ace-cpt, nasm-cpt, afa-cpt, ccc-slp, ccc-a, ms, np, pa, cphq, facp, headshot, cpt, cscs, pt, dpt, cde, ncbtmb`
4. Name NOT in FALSE_POSITIVES set (location names, business phrases)
5. Last name NOT in BUSINESS_SUFFIXES set
6. First name NOT in location prefixes: `san, los, las, la, new, port, fort, lake, mount, st, santa, el, del, de`

## Results (Sep 6, 2026)
| City | New Leads |
|------|-----------|
| Fresno | ~12 |
| Clovis | ~8 |
| Madera | ~6 |
| Visalia | ~8 |
| Tulare | ~7 |
| Hanford | ~8 |
| **Total** | **49** |

**All 49 leads:** Name-only (no email/phone), status='suspect', lead_score=40, source='web_theravive'

## Why Other Sources Failed
| Source | Reason for 0 Novel Leads |
|--------|--------------------------|
| NPI Registry | 100% saturated across all taxonomies + cities |
| Wellness.com | 331 candidates, all in DB after cross-source dedup |
| Meetup.com | All names matched existing leads (from atlanta_search) |
| FindYourTrainer | JSON-LD Person blocks; strict credential/biz filtering rejects all |
| Direct business sites | Blue Moon Yoga, Four Corners Yoga — repeat scraping yields 0 new |
| Healthgrades | Directory pages 404/JS; profile URLs not discoverable in cron |
| Intently.co | Email extraction + strict name validation rejects all |
| ThreeBestRated | Business-name suffix filtering rejects all entries |

## Critical: Filter BEFORE Insert
- 5 garbage leads inserted in earlier rounds required cleanup
- Pattern: `DELETE FROM people.people WHERE source IN (...) AND LOWER(first_name || ' ' || last_name) IN (...)`
- Always run novelty check + strict validation BEFORE any DB insert