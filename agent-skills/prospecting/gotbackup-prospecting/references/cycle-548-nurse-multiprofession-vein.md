# Cycle #548 -- Nurse track continued + fresno_search is a MULTI-PROFESSION vein

**Date:** 2026-08-24, Heartbeat #548 (deployed #5307-#5316: 5 nurses + 2 CA DRE + 1 CO DORA + 1 NV/RED + 1 AZ/ADRE). 192 straight cycles, 3,732 total.

## Deployment

- **fresno_search nurses (5):** Leticia Ramirez (leticia.ramirez@gmail.com), Karen Segovia (karensegovia657@gmail.com), Kavneet Sandhu (kavneet_2000@yahoo.com), David Stone (david.stone@bigfoot.com), Camille Joseph (camillejoseph@altavista.com).
- **CA DRE (2):** Sara Darby (Pasadena), Larry Mejia (Downey).
- **CO DORA (1):** James Sack (Fort Collins).
- **NV/RED (1):** Jade Fletcher (Las Vegas).
- **AZ/ADRE (1):** Rex Reeb (Mesa).

## KEY FINDING -- fresno_search is a RICH multi-profession source, not just nurses

`people.people` source=`fresno_search` has **11,882 rows**. The nurse vertical only taps the tip:

| occupation | rows |
|------------|------|
| pharmacist | 1,024 (+ 701 "pharmacist") |
| social worker | 815 (+ 534 "Social Worker, Clinical" + 236 "Social Worker") |
| nurse practitioner | 762 (+ 418 "Nurse Practitioner, Family" + 211 "Nurse Practitioner") |
| dentist | 622 (+ 363 "DDS - Dentist") |
| physician | 463 |
| physical therapist | 454 (+ 293 "Physical Therapist") |
| psychologist | 411 (+ 212 "Psychologist") |
| optometrist | 220 |
| dietitian, registered | 217 |
| chiropractor | 214 |
| PA-C - Physician | 226 |

All of these are HIPAA/data-heavy solo practitioners = Got Backup fits. Only nurses (NP/RN/LPN) have been mined so far (through #547-#548). The 45 fresh nurses found this cycle were after dedup against #508-#548 nurse deployments.

## Reusable filter script

`/tmp/gb_filter_548.py` -- extends the cycle #541/#543 roster filter to add the nurse track:
- Dumps `fresno_search` nurse rows: `COPY (SELECT id, first_name, last_name, city, state, occupation, primary_email, lead_score, status FROM people.people WHERE source='fresno_search' AND occupation ILIKE '%nurse%' AND primary_email LIKE '%@%') TO STDOUT WITH CSV HEADER`.
- Applies the same personal-domain whitelist + token-based name-match gate + email/name dedup.
- Adds `state='CA'` filter for nurses (fresno_search = Central Valley CA).

## Fresh-pool counts after #548 (ground truth from script, not reserve-pool text)

- fresno_search nurses: 45 fresh before deploy -> ~40 remain
- ca_dre_roster: 19 fresh -> ~17 remain
- co_dora_roster: 16 fresh -> ~15 remain
- nv_red_roster: 10 fresh -> ~9 remain
- AZ ADRE: 18 fresh -> ~17 remain

## Manual rejects still required (same residual false positives as #543)

- Joke local-parts: rdkingtut (Ron King), kangarakaroo (Keesok Kang).
- Spouse/couple local-parts: eallenparker (Elliot Allen + Parker), xyangjess (Xiao Yang + Jess), pkschmidtwans (Peter Schmidt + Wans).
- Wrong-state/country: Laura Lussier (West Vancouver BC), Steven Sommer (sksommerutah), Michelle Brown (mbrownhawaii), Courtney Brown (nycap.rr.com).
- Same-person multi-email: Rafael Teran (rafael.teran@cs.com AND rafael.teran@hotmail.com) -- deploy once.

## Next (#549)

Continue nurse track (~40 remain) as primary; next most-productive are the pharmacist/social-worker/dentist/physician sub-verticals INSIDE fresno_search (occupation filter swap = instant new vein, ~4,000+ rows).
