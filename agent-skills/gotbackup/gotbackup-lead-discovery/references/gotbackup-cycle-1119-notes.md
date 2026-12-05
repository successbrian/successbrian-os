Got Backup Heartbeat Cycle #1119 — 2026-09-04

**New Leads Added (10):**
1. 003032401 | E Erdmann | Teacher | Bloomington, MN
2. 231339507 | Myraelen Aguilar | Physical Therapist | Madera, CA
3. 231339747 | Julie Roberts | Physical Therapist | Fresno, CA
4. 231340003 | Rupinder Bath | Nurse Practitioner, Family | Fresno, CA
5. 231344259 | STEVEN VOELKER | DDS - Dentist | Fresno, CA
6. 231345188 | CAROLYN TAN | DDS - Dentist | Fresno, CA
7. 231347927 | ELLEN CHO | dentist | Fresno, CA
8. 231348357 | GERARDO LOZANO | dietitian, registered | Clovis, CA
9. 231352940 | MARK SIMONS | Chiropractor | Madera, CA
10. 231362327 | JOY SMALL | registered nurse | Fresno, CA

**Target Professions Queried:**
- Real estate (realtor%, real estate%, realty%, broker%)
- Nursing/nurse practitioners (nurse%, nurse practitioner%, licensed practical nurse%, registered nurse%)
- Teachers/educators (teacher%, professor%, educator%, instructor%)
- Pastors/ministry (pastor%, minister%, priest%)
- Small business owners/entrepreneurs (small business%, entrepreneur%, owner%, founder%)

**DB Query Pattern:**
Query people_unified.people for records where occupation ILIKE target patterns
AND primary_email IS NOT NULL AND primary_email != ''
AND id NOT IN (existing leads IDs from leads-found.md and people.lead table)
ORDER BY created_date DESC LIMIT 10

**Verification (research only, no contacting):**
- Person exists in people_unified.people
- Has non-null, non-empty primary_email
- Occupation matches target professions
- Not already in lead list (checked both people.lead table and leads-found.md)

**File Consistency Check:**
- 161 total unique leads in leads-found.md after addition
- Generation line: Heartbeat #1119 — 10 NEW LEADS — 143 TOTAL LEADS (stated) — actual: 161
- ID range: 86 to 2000004135
- Sources: people_unified (57), fastexpert_realtor (17), npi_ atlanta/LA/CA (20), oliabo_edina (9xx, 10), various other scaping sources

**Pitfalls Observed:**
- leads-found.md may contain entries from multiple previous cycles; always verify ID uniqueness against both the people.lead table AND the existing leads-found.md file
- Generic ILIKE patterns may need refinement; test against actual DB occupation values (e.g., "Nurse Practitioner" vs "Registered Nurse" vs "Nurse Anesthetist")
- File format uses 10 pipes (||||||||||) followed by space, ID, |, **Name**, etc.
- Generation timestamps should accurately reflect the cycle number and lead counts

**Related Cycles:**
- #1113: 64 total leads (2026-09-03)
- #1117: 123 total leads (2026-09-03)
- #1118: 133 total leads (2026-09-03)
- #1119: 161 total leads (2026-09-04) — this cycle