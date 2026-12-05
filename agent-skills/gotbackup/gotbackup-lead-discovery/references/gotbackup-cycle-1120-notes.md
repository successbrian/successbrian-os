# Got Backup Heartbeat Cycle #1120 — 2026-09-04

**New Leads Added (10):**
1. 231340660 | Daniel Sawyer | Nurse Practitioner, Family | Clovis, CA
2. 231340643 | Marian Sams | Nurse Practitioner, Family | Fresno, CA
3. 231317966 | Ashley Robinson | Pastor - Christian Education and Community Engagement | Decatur, GA
4. 231340506 | Jenina Muscat | Nurse Practitioner | Fresno, CA
5. 288595953 | Angela Ogle | Yoga Teacher | Richfield, MN
6. 231340357 | Sukhpreet Kaur | Nurse Practitioner, Family | Visalia, CA
7. 229191779 | Emily Elrod | Registered Nurse, General Practice | Rockvale, TN
8. 231340254 | Jessica Halstead | Nurse Practitioner, Family | Fresno, CA
9. 229970083 | Nolan Kennedy | Chiropractor | Cedar Rapids, IA
10. 229194470 | Amanda Barton | Nurse Practitioner, Family | Gallatin, TN

**Target Professions Queried:**
- Real estate (realtor%, real estate%, realty%, broker%)
- Nursing/nurse practitioners (nurse%, nurse practitioner%, licensed practical nurse%, registered nurse%)
- Teachers/educators (teacher%, professor%, educator%, instructor%)
- Pastors/ministry (pastor%, minister%, priest%)
- Small business owners/entrepreneurs (small business%, entrepreneur%, owner%, founder%)
- Wellness/chiropractic/massage therapy (chiropractor%, massage therapist%, wellness%, yoga%)

**DB Query Pattern:**
Query `people_unified.people` for records where occupation ILIKE target patterns
AND primary_email IS NOT NULL AND primary_email != '' AND primary_email ~* '@'
AND id NOT IN (existing 161 leads from leads-found.md)
ORDER BY created_date DESC LIMIT 10

**Verification (research only, no contacting):**
- Person exists in people_unified.people
- Has non-null, non-empty primary_email with @ symbol
- Occupation matches target professions
- Not already in lead list (checked against 161 existing IDs in leads-found.md)

**File Consistency Check:**
- 171 total unique leads in leads-found.md after addition (was 161)
- Generation line: Heartbeat #1120 — 10 NEW LEADS — 171 TOTAL LEADS
- ID range: 86 to 2000004135
- Sources: people_unified (57), fresno_search (30+), npi_nashville (15+), atlanta_search/church_staff (10+), fastexpert_realtor (17), oliabo_edina (10+), various other scraping sources

**Professions Covered This Cycle:**
- Nurse Practitioners: 7 (Daniel Sawyer, Marian Sams, Jenina Muscat, Sukhpreet Kaur, Jessica Halstead, Amanda Barton, plus Rupinder Bath from previous)
- Registered Nurses: 1 (Emily Elrod)
- Pastor/Ministry: 1 (Ashley Robinson)
- Yoga/Wellness: 1 (Angela Ogle)
- Chiropractor: 1 (Nolan Kennedy)

**Next Cycle Guidance:**
Run the same DB query pattern. Prioritize leads not yet in leads-found.md. Target 5-10 new prospects per 15-minute heartbeat cycle. Consider expanding search to include physical therapists, dentists, and counselors/therapists as they also handle sensitive client data.