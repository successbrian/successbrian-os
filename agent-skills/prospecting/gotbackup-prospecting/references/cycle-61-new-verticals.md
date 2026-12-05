# Cycle #61 New Verticals — Music Therapists & Counselors

Discovered 2026-08-07 during Cycle #61. Both are untapped NPI Chicago micro pipelines with 100% phone-verified records.

## Music Therapists (14 Chicago Phone-Verified)

**Profession:** Board-certified music therapists (MT-BC credential). Use music interventions for physical, emotional, cognitive, and social needs. Manage: clinical assessment documentation, treatment plans, progress notes, session recordings, HIPAA-governed patient data, board certification records.

**Why Got Backup fits:** Clinical documentation spanning years of patient therapy sessions, all stored on personal devices with zero institutional backup. MT-BC board certification requires continuing education documentation — regulated professional data.

**Full roster (all source=npi_chicago_micro, all Chicago area codes):**

| Name | Phone | Area | Notes |
|------|-------|------|-------|
| Aaron Joseph Krings | 847-924-9185 | 847 | North Shore |
| Allison Marie Dunn | 312-738-2646 | 312 | Downtown |
| Andra Duncan | 847-425-9708 | 847 | North Shore |
| Cara E. Paden | 312-767-0081 | 312 | Downtown |
| Carla Hearl Morton | 847-604-1519 | 847 | North Shore |
| Christine M Irwin | 847-448-8335 | 847 | North Shore |
| Elizabeth Ann Kimura | 847-341-7993 | 847 | North Shore |
| Emma Traubert | 847-580-3443 | 847 | North Shore |
| Kaillie Enser Wark | 312-227-2923 | 312 | Downtown |
| Laura Kuper | 847-830-3399 | 847 | North Shore |
| Rachael Shifrin | 312-515-6161 | 312 | Downtown |
| Shira Simon | 847-651-6005 | 847 | North Shore |
| Sonia Wakana Bourdaghs | 773-877-0649 | 773 | City neighborhoods |
| Zachary Kritzer | 708-620-2373 | 708 | South suburbs |

**Deployment plan (ACTUAL vs PLANNED):** Planned for Cycle #62 but deferred to Cycle #65 due to social worker/SLP/RN pipeline prioritization. **5 deployed in Cycle #65 (#701-#705: Krings 847, Dunn 312, Bourdaghs 773, Kritzer 708, Paden 312) across all 4 Chicago area codes.** + **5 more in Cycle #67 (#721-#725: Duncan 847, Irwin 847, Kimura 847, Morton 847, Traubert 847 — ALL 847 North Shore).** 10 of 14 deployed. ~4 remaining: Kuper (847), Shifrin (312), Simon (847), Wark (312). ~1 cycle for closeout.

**Query pattern:**
```sql
SELECT id, full_name, phone, notes
FROM lead_scraper.oliabo_leads
WHERE source = 'npi_chicago_micro'
  AND notes ILIKE '%Music Therapist%'
  AND (phone LIKE '312%' OR phone LIKE '773%' OR phone LIKE '847%'
       OR phone LIKE '708%' OR phone LIKE '630%' OR phone LIKE '224%')
ORDER BY full_name;
```

## Counselors Page=2 (23 Chicago Phone-Verified)

**Profession:** Licensed Clinical Professional Counselors (LCPCs) and Licensed Professional Counselors (LPCs). Distinct from MFTs — counselors focus on individual mental health, substance abuse, career counseling, and behavioral health. Manage: client therapy documentation, treatment plans, progress notes, crisis intervention records, HIPAA-governed behavioral health data.

**Why Got Backup fits:** Behavioral health documentation with multi-year patient histories — a data breach exposes sensitive mental health records. Solo practitioners with zero IT staff.

**Full roster (page=2, all source=npi_chicago_micro):**

| Name | Phone | Area |
|------|-------|------|
| Alison Rose Alden | 847-208-6410 | 847 |
| Angela Adams Ali | 312-371-0562 | 312 |
| Beatrice Allen | 312-730-3966 | 312 |
| Constance V Alexander | 847-276-3074 | 847 |
| Cristina Alexander | 312-722-7162 | 312 |
| Danielle Alfirevic | 773-671-5677 | 773 |
| Ellen M Aldridge | 312-761-4747 | 312 |
| Esperansa Alatorre | 773-293-8431 | 773 |
| Farah S Alhaidar | 312-278-7083 | 312 |
| Fatima Ahmed | 773-236-7574 | 773 |
| Hodan A Ahmed | 773-754-9777 | 773 |
| Jacob Ralph Aimers | 312-221-3951 | 312 |
| Jessica Albright | 312-569-0742 | 312 |
| Jessica R. Alfred | 773-250-9919 | 773 |
| Joanna Alexis | 773-739-9079 | 773 |
| Kadijat T Alaka | 773-746-5905 | 773 |
| Kelly A Alexander | 847-451-5338 | 847 |
| Lahab Hassan Al-samarrai | 312-343-1967 | 312 |
| Larsarene Schenetta Alexander | 312-219-2420 | 312 |
| Nicole Sarpomaa Akuoko | 708-654-1929 | 708 |
| Sevil Aksoy | 773-242-7557 | 773 |
| Sigrid Alexandersen | 312-213-2530 | 312 |
| Victoria Albarracin | 773-799-6372 | 773 |

**Deployment plan (ACTUAL vs PLANNED):** Originally held for Cycle #63+, deployed Cycle #65 (5: Alfirevic 773, Alatorre 773, Ahmed 773, Aimers 312, Alhaidar 312) + Cycle #67 (5: Alden 847, Ali 312, C Alexander 847, C Alexander 312, Aldridge 312). 10 of ~23 deployed. ~13 fresh remaining: Akuoko, Al-samarrai, Alaka, Albarracin, Albright, Alfred, Alexandersen, Alexis, Kelly A Alexander, Larsarene Alexander, Sigrid Alexandersen + a few more. ~2-3 cycles at 5/cycle. ALL 6 Chicago area codes represented.

**Potential page=1:** Check if page=1 counselors exist in the scraper DB — this pipeline may have 50+ names across pages 0-2.

**Query pattern:**
```sql
SELECT id, full_name, phone, notes
FROM lead_scraper.oliabo_leads
WHERE source = 'npi_chicago_micro'
  AND notes ILIKE '%Counselor%'
  AND (phone LIKE '312%' OR phone LIKE '773%' OR phone LIKE '847%'
       OR phone LIKE '708%' OR phone LIKE '630%' OR phone LIKE '224%')
ORDER BY full_name;
```
