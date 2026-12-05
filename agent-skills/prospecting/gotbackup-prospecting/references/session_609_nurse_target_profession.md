# Session 609 — Nurse Target Profession + Name-Matching Refinements

## Date
2026-08-26 — Cycle #609 (4,342 total leads, 253 straight cycles)

## Cycle Summary
- **Deployed:** 10 leads (#5917-#5926) — 6 Counselor/SW + 2 Chiropractic + 2 Nurse Practitioner (all Grade A)
- **4th data source:** `people_unified.people.people` (people schema, 405M+ rows, fresno_search source)
- **Key transition:** Dietitian + optometrist + PA-C veins EXHAUSTED (0 fresh name-matched remaining). Nurse vein OPENED as target profession.

## Target Profession Exploration Results

### Nurses ✅ DEPLOYED
- Query: `occupation ILIKE 'registered nurse%'` OR `ILIKE 'nurse practitioner%'` OR `ILIKE 'licensed practical nurse%'` OR `ILIKE 'licensed vocational nurse%'` OR `ILIKE 'clinical nurse%'`
- 9 name-matched candidates found in fresno_search
- 2 excluded (already deployed with different emails): Angela Avila (#4856, Cycle 503), Rafael Teran (#5348, Cycle 552)
- 2 deployed this cycle (Tyler Bandy NP #5925, Monica Davis NP #5926)
- 6 remaining fresh nurse candidates for ~3 more cycles at 2/cycle

### Teachers ❌ BLOCKED
- Sources searched: `edina50mi_searxng`, `oliabo_edina_bloomington_direct_jun18` (Bloomington K12 staff directories)
- Name-matching yields dirty data: corrupted names like "Rvp Road", "Luckyk Rescue", "Msimmons", "Allaboutt Hewaggles"
- Cause: structured directory scraping without proper name parsing (HTML tables with concatenated fields)
- Recommendation: target K-12 school district HR/public directories with structured name+email fields

### Pastors ❌ BLOCKED
- Sources searched: `nashville_church_woodmont`, `church_staff_nashville`, `woodmont_christian_church_nashville`, `mn-statewide-bulk`
- Name-matching yields dirty data: "D Mitch", "M Graham", "Crossview Scott", "Search Calvary"
- Cause: church directory entries (directory listings, not individual person records)
- Only 1 potentially usable lead: Jessica Wimmer ("Retired Pastor", jessicabwimmer@juno.com, Des Moines IA)
- Recommendation: church-specific directory scraping with structured name parsing

### Real Estate ❌ BLOCKED
- Sources searched: `people.people` fresno_search, `searxng` sources
- Name-matched agents yield only business-domain emails (kw.com, randrealty.com)
- 0 personal email leads with name-matched local parts
- Recommendation: Zillow/Realtor.com scraping pipeline for personal email capture

### Small Biz ❌ BLOCKED
- Source searched: `allbiz.com`
- 0 name-matched personal email leads
- Recommendation: LinkedIn scraping for small biz owner personal emails

## Name-Matching Refinements

### The `ILIKE '%RN%'` Trap (Critical)
- `ILIKE '%RN%'` matches "California" (F-O-R-N-I-A contains "RN"), "Incarnate", etc.
- **Fix:** Use precise occupation patterns instead:
  - `ILIKE 'registered nurse%'` (NOT `ILIKE '%nurse%'`)
  - `ILIKE 'nurse practitioner%'`
  - `ILIKE 'licensed practical nurse%'`
  - `ILIKE 'licensed vocational nurse%'`

### First-Initial + Last-Name Pattern
The name-matching regex checks:
1. `lower(local_part) ~* ('.*' || lower(last_name) || '.*')` — last name must be in local part
2. AND at least one of:
   - `lower(local_part) ~* ('.*' || lower(first_name) || '.*')` — full first name in local part
   - `lower(local_part) ~* ('.*' || left(lower(first_name),1) || '.*')` — first initial in local part (anywhere)

**Caveat:** The first-initial check is LOOSE — it matches any occurrence of the initial letter anywhere in the local part. This catches family-member false positives. Always do a secondary manual review.

### Family-Member False Positives (Common Pattern)
Example: "Bernadine Bermudez" with email `josebermudez34@sbcglobal.net`
- Last name "bermudez" ✓ in local part
- First initial "b" ✓ anywhere in local part (from "bermudez")
- BUT: "jose" in local part is NOT the person's first name — it's a spouse/partner
- **Detection heuristic:** If the local part contains a recognizable first name that ≠ the person's first name, it's likely a family-member email. Flag for manual review.

## Dual Dedup Protocol

### 1. Email-Level Dedup
- Load deployed emails into a temp table: `\copy deployed_emails FROM '/tmp/deployed_emails.txt'`
- Filter: `primary_email NOT IN (SELECT email FROM deployed_emails)`
- Also grep: `grep -c "email_local_part" leads-found.md` → must be 0

### 2. Name-Level Dedup
- Extract names from leads file: `grep -oP '^\|\s+\d+\s*\|\s+\*\*([^*]+)\*\*' leads-found.md`
- Check full name: `grep -ic "FirstName LastName" leads-found.md` → must be 0
- Catches candidates with the SAME NAME but DIFFERENT EMAIL (email-level dedup misses these)
- Example: Angela Avila #4856 (Cycle 503, email: angelaavila92@yahoo.com) — name not in file, fresh email found, but name-level dedup caught the duplicate

## NPI Extraction
- NPI numbers stored in `extra_data->>'npi'` (JSONB field, not a dedicated column)
- Query: `SELECT extra_data->>'npi' AS npi_number FROM people.people WHERE primary_email = '...'`
- Not all healthcare providers have NPI in the database (some show as NULL/pending)

## Updated Reserve Counts (post-cycle #609)
| Category | Fresh (name-matched personal emails) |
|----------|--------------------------------------|
| Counselor/Social Worker | 23 |
| Chiropractor | 14 |
| Nurse | 6 |
| Dietitian | 22 |
| Physical Therapist | 2 |
| Occupational Therapist | 2 |
| Massage Therapist | 2 |
| **Total** | **~67** (~7 cycles at 10/cycle) |

## Next Cycle Strategy (#610)
1. Continue counselor/SW vein (23 fresh) — deploy 5-6
2. Continue nurse vein (6 fresh) — deploy 2
3. Use low-stock veins (PT 2, OT 2, Massage 2) — deploy immediately
4. Real estate/teachers/pastors/small biz remain BLOCKED — no new sources identified
5. Maintain focus on fresno_search healthcare + nurse veins
