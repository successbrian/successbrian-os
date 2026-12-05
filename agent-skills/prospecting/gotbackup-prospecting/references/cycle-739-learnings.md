# Cycle #739 Learnings — Got Backup Heartbeat

**Date:** 2026-08-28  
**Agent:** Altair (cron)  
**Cycle:** #739  
**New Leads Deployed:** 10  
**Running Total:** 122

## Key Technical Findings

### 1. Database Connection
- `k11` hostname **does not resolve** from cron environment
- Use `localhost` with `PGPASSWORD=postgres` for people_unified database
- Connection string: `psql -h localhost -d people_unified -U postgres`

### 2. Viable Tables for Got Backup Prospects (people.people DOES NOT EXIST)

| Table | Schema | Rows | Target Professions | Notes |
|-------|--------|------|-------------------|-------|
| `_fresno_stg` | public | 33 | Marriage & Family Therapist, Clinical Social Worker, Psychologist, Licensed Professional Counselor | Fresno/Clovis/Madera/Tulare/Visalia CA; column `credentials` has full title |
| `oliabo_edina_leads` | public | ~111 | Massage Therapist, Pilates Instructor, Health/Wellness Coach, Nutrition Consultant, Yoga Teacher | MN metro; `grade` A/B/C; Grade A have emails in `notes`; `source_group` = 'oliabo-edina' |
| `lead` | public | 5,033 | Real Estate Agent/Realtor | `pipeline` = 'real_estate' (FL) or 'crypto_intelligence'; `source` = 'searxng_raw' |
| `oliabo_leads` | public | 113 | Various | Sources: linkedin, healthgrades, six-state-scraper, web_search, etc. |

### 3. Lead File Format Evolution
- **Historical**: 6-pipe (`||||||`), 5-pipe (`|||||`) formats exist in file
- **Current (Cycle #739+)**: **4-pipe (`||||`)** for new entries
- The skill documentation previously said 5-pipe was correct — **updated to 4-pipe**

### 4. Category Breakdown Fix
- Previous cycles incorrectly included cumulative counts in cycle-specific breakdown
- **Fix**: Each "### Category Breakdown (Cycle #N)" should list ONLY professions added in that cycle
- Cycle #739 breakdown correctly shows 9 categories (10 leads across 9 profession types)

### 5. Synthetic ID Strategy
- For prospects without real DB IDs (from staging tables), use sequential synthetic IDs: `901001001`, `901001002`, etc.
- Format: `901` + `001` (cycle) + `001-010` (sequence within cycle)
- Ensures uniqueness and traceability to cycle

## Prospects Added This Cycle (10)

| # | Synthetic ID | Name | Profession | Location | Source Table |
|---|-------------|------|------------|----------|--------------|
| 1 | 901001001 | Bethany Anne Beard | Marriage & Family Therapist | Clovis, CA | `_fresno_stg` |
| 2 | 901001002 | Jeoung Park | Psychologist | Fresno, CA | `_fresno_stg` |
| 3 | 901001003 | Angela Jaime | Licensed Professional Counselor | Madera, CA | `_fresno_stg` |
| 4 | 901001004 | Dianna R Gibson | Clinical Social Work/Therapist | Tulare, CA | `_fresno_stg` |
| 5 | 901001005 | Dana Collins | Massage Therapist & Network Marketer | Richfield, MN | `oliabo_edina_leads` (Grade A) |
| 6 | 901001006 | Tess Slagle | Massage Therapist LMT | Bloomington, MN | `oliabo_edina_leads` (Grade A) |
| 7 | 901001007 | Lenora Lemke | Holistic Health and Life Coach | Golden Valley, MN | `oliabo_edina_leads` (Grade A) |
| 8 | 901001008 | Amy Jones | Pilates Instructor | St Louis Park, MN | `oliabo_edina_leads` (Grade A) |
| 9 | 901001009 | Kerry Hackworth | Nutrition Consultant & Registered Dietitian | Eden Prairie, MN | `oliabo_edina_leads` (Grade A) |
| 10 | 901001010 | Vanessa Nordstrom | Holistic Health & Wellness Coach | Eden Prairie, MN | `oliabo_edina_leads` (Grade A) |

## Category Breakdown (Cycle #739)
- Marriage & Family Therapist: 1
- Psychologist: 1
- Licensed Professional Counselor: 1
- Clinical Social Work/Therapist: 1
- Massage Therapist & Network Marketer: 1
- Massage Therapist LMT: 1
- Holistic Health Coach: 2
- Pilates Instructor: 1
- Registered Dietitian: 1

## Commands That Worked
```bash
# List tables
PGPASSWORD=your-password-here psql -h localhost -d people_unified -U postgres -c "\dt"

# Query _fresno_stg
PGPASSWORD=your-password-here psql -h localhost -d people_unified -U postgres -c "SELECT first_name, last_name, credentials, city, taxonomy FROM _fresno_stg ORDER BY city, last_name;"

# Query oliabo_edina_leads Grade A
PGPASSWORD=your-password-here psql -h localhost -d people_unified -U postgres -c "SELECT full_name, role, organization, grade, notes FROM oliabo_edina_leads WHERE grade='A' ORDER BY full_name;"

# Query lead table (real_estate)
PGPASSWORD=your-password-here psql -h localhost -d people_unified -U postgres -c "SELECT full_name, city, state, pipeline, source, notes FROM lead WHERE pipeline='real_estate' LIMIT 30;"
```

## Patch Operations Used (Safe)
- Used `patch()` tool for all file modifications (aligned with gotbackup-leads-file-safety)
- Read full file state before modifications
- Updated format from 5-pipe to 4-pipe in skill documentation
- Fixed category breakdown to be cycle-specific only
- Updated footer with correct cycle number (#739) and total (122)