# Cycle #207 — Midwest Oliabo_leads Continuation Harvest

**Date:** 2026-08-08
**Cycle:** #207
**Deployed:** 10 leads (#2103-#2112)
**Source:** `oliabo_leads` table in `people_unified` (sudo -u postgres psql)

## Deployment Summary

All 10 from the Midwest oliabo_leads pipeline. Cross-referenced via dot-star Python regex against 6-pipe entries. 11 confirmed fresh candidates found; 10 deployed (1 held: Leora Dappen Q65 with FL area code phone — anomaly, held for review).

| # | Name | Profession | Location | Q | Contact |
|---|------|-----------|----------|---|---------|
| 2103 | Byron Jacobson | Massage Therapist, 44yr | St Louis Park, MN | 85 | email |
| 2104 | Fernanda Matsuda | RD Nutritionist | Eden Prairie, MN | 75 | email |
| 2105 | Tara Zauhar | CSSD Sports Dietitian | St Louis Park, MN | 75 | phone |
| 2106 | Jennifer Kling | Functional Nutritionist | Sturgis, SD | 70 | phone |
| 2107 | Dr. Katy Frega | DC+ND+FIAMA Chiropractor | Quad Cities, IA | 70 | — |
| 2108 | Erin Hulse | RD, Children's Omaha | Omaha, NE | 70 | email |
| 2109 | Melanie Beasley | RD, 30+ yr | Eagan, MN | 65 | phone |
| 2110 | Dr. Heather Yost | DC, 22yr practice | Urbandale, IA | 65 | — |
| 2111 | Annie Ailts | 5-Credential RD | Sioux Falls, SD | 65 | — |
| 2112 | Rebecca Mohning | RD, Omaha metro | Omaha, NE | 65 | phone |

## Pool Status After #207

- **Total deployed from oliabo_leads:** 30 of 77 (39%)
- **Remaining undeployed:** 48 (avg Q60.8, max 75, min 50)
- **States represented in remaining pool:** MN, IA, SD, NE, ND, WI
- **Quality tiers remaining:** Q75 (1), Q70 (3), Q65 (8), Q60 (15), Q55 (11), Q50 (10)
- **Contact availability:** Most Q50-60 are phone-only or no-contact; ~5 have verified emails

## Insertion Script Pitfall — RECURRED

The Python insertion script dropped old cycle summaries on first run — same pitfall as cycles #178, #195, #200. Root cause: `new_lines = before + new_leads + [new_cycle_summary]` omitted `+ after`. Fixed by adding `+ after` to the concatenation. Backup at `leads-found.md.bak.cycle207` enabled instant recovery.

**PITFALL UPDATE:** This bug recurs because the instinct is to build "before + new + new_summary" and forget everything after the insertion point. The backup-before-insertion pattern (`cp leads-found.md leads-found.md.bak.cycleNNN`) is the single most important safety net.

## Competitive Intel

- **Clientforce CRM: CONFIRMED DEAD** — domain parked on GoDaddy. Browser navigation returns "Access Denied." Remove from all research lists. First flagged #206, confirmed #207.
- n8n: affiliate program confirmed (pricing page FAQ) — relevant for Got Backup rep toolkit.

## Strategy #208

- Continue oliabo_leads harvest: target Q60-65 with phone numbers
- FL real estate: 5 new cities from 100+ untapped pool
- Hy-Vee RD talent pool: store locator scraping investigation
