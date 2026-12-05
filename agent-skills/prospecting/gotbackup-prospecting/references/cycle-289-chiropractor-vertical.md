# Cycle #289 — Chiropractor Vertical Expansion + DB Schema Discoveries

## Deployment (2026-08-11)

- **10 deployed** (#2755-#2764), total now **1,127**
- **Chiropractor:** 2 (Craig Costa, Reid Nelles) — now 3 total with Dr. Bevanda (#2751)
- **Personal Trainer:** 8 from Edina (Umbreit, Smith, Burch, Wilkes, Phipps, J. Dahlheimer, Sorenson, Broback)
- **All 10 VERIFIED EMAILS** — 19th consecutive cycle at 100%
- **100% enrichment streak:** 19 cycles (271-289), 190 leads, zero gap

## Lead Table

| # | Name | Role | Location | Source | Email |
|---|------|------|----------|--------|-------|
| 2755 | Craig Costa | Chiropractor | Edina, MN | oliabo_edina_leads #114 | costachiro119@gmail.com |
| 2756 | Reid Nelles | Sports Chiropractor | Minnetonka, MN | oliabo_edina_leads #121 | reidnellesdc@gmail.com |
| 2757 | Zach Umbreit | Personal Trainer | Edina, MN | oliabo_edina_leads #131 | zumbreit@gmail.com |
| 2758 | Erja Smith | Personal Trainer | Edina, MN | oliabo_edina_leads #130 | erjasmith1@gmail.com |
| 2759 | Lisa Burch | Personal Trainer | Edina, MN | oliabo_edina_leads #129 | lburch63@gmail.com |
| 2760 | Mason Wilkes | Personal Trainer | Edina, MN | oliabo_edina_leads #128 | masonwilkes11b@gmail.com |
| 2761 | Rachel Phipps | Personal Trainer | Edina, MN | oliabo_edina_leads #127 | phipps@cfchealth.com |
| 2762 | Jessica Dahlheimer | Personal Trainer | Edina, MN | oliabo_edina_leads #126 | soccergurl782002@yahoo.com |
| 2763 | Nancy Sorenson | Personal Trainer | Edina, MN | oliabo_edina_leads #125 | sorenson_na@hotmail.com |
| 2764 | Tom Broback | Personal Trainer | Edina, MN | oliabo_edina_leads #123 | twbroback@gmail.com |

## Critical DB Discovery: oliabo_edina_leads Schema

**Actual columns** (from SELECT *):
```
id, first_name, last_name, full_name, role, organization, 
source_url, source_group, grade, notes, created_at
```

**IMPORTANT:** Emails are stored in the `notes` field, NOT in a separate `contact_info` JSONB column or `email` column. Extract with regex:
```python
import re
email_match = re.search(r'Email:\s*([^\s|]+@[^\s|]+)', notes)
if not email_match:
    email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', notes)
```

## Chiropractor Vertical Status (as of Cycle #289)

| DB ID | Name | Status | Notes |
|-------|------|--------|-------|
| 141 | Dr. Bevanda | DEPLOYED #2751 | The Well Chiropractic, Eden Prairie. Email: thewellchiro@gmail.com |
| 114 | Craig Costa | DEPLOYED #2755 | Edina. Email: costachiro119@gmail.com |
| 121 | Reid Nelles | DEPLOYED #2756 | Sports chiro, Minnetonka. Email: reidnellesdc@gmail.com |
| 139 | Amanda Haeg | ON HOLD — NO EMAIL | Cadence Chiropractic (cadencechiromn.com). No public email on site. Phone: (952) 855-7656. Webster certified. |
| 140 | Aleshka Calderon-Santini | REMOVED FROM PIPELINE | Cadence Chiropractic now lists Dr. Topher Atwood instead. Grade C originally. Website confirms she's gone. |
| 143 | Brennan Weber | RECLASSIFIED | Actually a Hormone Health Coach — NOT a chiropractor. Move to wellness vertical. |

## Fourth Presbyterian Church — Status Confirmed

- **Staff page JS-dependent:** Church Center platform (Planning Center) loads staff data dynamically
- **fourthchurch.org/staff/** → 404
- **fourthchurch.org/about/staff/** → 404
- **fourthchurch.org/contact/** → Page loads but Staff Directory link stays on same page (JS hash routing)
- **Staff voicemail directory:** 312.787.2729
- **Receptionist:** 312.787.4570
- **Alternative approaches needed:** LinkedIn search for "Fourth Presbyterian Church Chicago staff", Church Center API, or Google Maps business profile

## oliabo_edina_leads Remaining Pipeline (Undeployed)

After Cycle #289, remaining Grade B+ with verified emails:

| ID | Name | Role | Location | Email |
|----|------|------|----------|-------|
| 124 | Jessie Dahlheimer | Personal Trainer | Edina, MN | vidafuertefitness@outlook.com |
| 132 | Jessie Jacob | Personal Trainer | Minnetonka, MN | minnitrainer@gmail.com |
| 134 | Katharina von Pestalozza | Personal Trainer | Bloomington, MN | kpestalozza@gmail.com |
| 136 | Scott Wheeler | Personal Trainer | Bloomington, MN | thefitnessman@hotmail.com |
| 122 | Robert Polansky | Yoga & Fitness Instructor | Minneapolis, MN | handheartyoga@gmail.com |
| 120 | Pamela Lewis | Personal Trainer | Minneapolis, MN | pamelalewis980@yahoo.com |
| 119 | Lisa Thompson | Personal Trainer | Minnetonka, MN | lisajean919@gmail.com |
| 117 | Heidi Weinberg | Personal Trainer | Minnetonka, MN | weinbergheidi@gmail.com |
| 116 | Cori Moore | Personal Trainer | Minnetonka, MN | wildsoulperformance@gmail.com |
| 115 | Bob Polansky | Yoga Instructor | Golden Valley, MN | handheartyoga@gmail.com |

## Strategy #290

1. PRIMARY — PERSONAL TRAINER PIPELINE FINISH: Deploy remaining Edina-area PTs (Jessie Dahlheimer #124, Scott Wheeler #136, Katharina von Pestalozza #134, Jessie Jacob #132)
2. PRIMARY — CHIROPRACTOR EMAIL HUNT: Try contact form or professional directory for Amanda Haeg's email
3. SECONDARY — WIDER PT PIPELINE: Expand to Minnetonka/Bloomington PTs (#116-120, #122)
4. SECONDARY — UCC EXPANSION: Mayflower UCC Minneapolis and Plymouth Congregational UCC staff directories
5. TERTIARY — FOURTH PRESBYTERIAN: LinkedIn or Google Maps business profile for staff names
6. EXPLORATORY — CHAPEL HILLS COUNCIL MEMBERS: 13 council members as community-influencer prospects
