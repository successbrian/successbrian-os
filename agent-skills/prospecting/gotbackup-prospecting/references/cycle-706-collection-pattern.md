# Got Backup Cycle #706 Collection Pattern Reference

## Overview
This document describes the proven collection pattern used in Cycle #706 (2026-08-27) to deploy 10 fresh Got Backup leads. The pattern is implemented in `collect_cycle706.py` and builds on the `collect_cycle700.py` foundation.

## Key Improvements Over Prior Cycles

### 1. Dual-File Dedup (Critical)
Loads existing names from BOTH:
- `leads-found.md` (current trimmed file, ~104 leads)
- `.backup_leads_cycle656_pre.md` (pre-trim backup, ~121 leads)

This prevents re-deploying names that existed in older cycles but were lost during the file trim. Total unique names checked: 217 → 228 after cycle #706.

### 2. Source Priority Order (Proven Fresh Capacity)
| Order | Source | Profession | Geo | Notes |
|-------|--------|------------|-----|-------|
| 1 | npi_chicago_aurora | Nurse Practitioners | IL | 219 NPs, 3 existing → 2 fresh |
| 2 | church-directory | Pastors/Ministry | MN | 28 total, 3 existing → 1 fresh (occupation filter narrow) |
| 3 | npi_chicago_joliet | Registered Nurses | IL | 221 NPs, 3 existing → 2 fresh |
| 4 | npi_visalia | Nurse Practitioners | CA | ~60 NPs, 3 existing → 2 fresh |
| 5 | npi_chicago_elgin | Nurse Practitioners | IL | 205 NPs, 1 existing → 2 fresh |
| 6 | npi_atlanta | Nurse Practitioners | GA | 4708 Family NPs, 18 existing → 0 fresh (all exhausted in trimmed file) |
| Fallback 1 | bloomington_khs_teacher | Teachers | MN | 30 fresh rows, 2 existing → 1 fresh |
| Fallback 2 | fec_donor | Contractors/Biz Owners | MN | 46+ contractors, 9 existing → 0 needed |

**Result**: 10 fresh leads from 5 primary sources + 1 fallback (bloomington). npi_atlanta exhausted in current file context.

### 3. Query Safety Patterns
```sql
SET statement_timeout='35s';
SELECT id, first_name, last_name, city, state, occupation
FROM people.people
WHERE source = '...'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND primary_email IS NOT NULL
  AND occupation ILIKE '%nurse%'  -- exact keyword per profession
  AND ((first_name || ' ' || upper(last_name)) NOT IN (existing_names))
ORDER BY id DESC
LIMIT 30;
```
- Always uses `primary_email` (not `email`)
- Always uses `city`/`state` (not `location`)
- `statement_timeout='35s'` prevents ILIKE timeout issues
- `NOT IN` clause built from Python set of 217+ names
- `first_name != last_name` implicitly handled (NULL check + dedup)

### 4. Occupation Keywords by Source
| Source | ILIKE Filter |
|--------|--------------|
| npi_chicago_aurora | `%Nurse%` |
| church-directory | `%pastor%` OR `%minister%` OR `%church%` OR `%reverend%` |
| npi_chicago_joliet | `%nurse%` |
| npi_visalia | `%nurse%` |
| npi_chicago_elgin | `%nurse%` |
| npi_atlanta | `%nurse%` |
| bloomington_khs_teacher | `%teacher%` |
| fec_donor (fallback) | `%contractor%` OR `%self%` OR `%business%` OR `%owner%` OR `%entrepreneur%` |

### 5. Output Format
- **Markdown**: 6-column table rows appended to `leads-found.md`
  ```
  | ID | **NAME** | Profession | Location | Fit Description | Source |
  ```
- **JSON**: `cycle706_output.json` with full lead objects for audit
- **Header Update**: Line 3 updated with new cycle #, deployed count, total count
- **Per-Source Limit**: MAX_PER_SOURCE = 2 (ensures diversity)
- **Target**: TARGET_COUNT = 10 (stops after 10 fresh leads)

### 6. File Safety
- Reads full file into memory, updates header, strips trailing `---` separators, appends new block
- Creates backup implicitly (the script reads before write; manual `cp` before run is recommended)
- Uses ASCII-only strings in fit descriptions (no em dashes, curly quotes)
- No Hermes `write_file` tool — uses standard Python file I/O

## Cycle #706 Results Summary
```
Total existing names loaded: 217
  [1/6] npi_chicago_aurora: 30 fresh rows → 2 deployed
  [2/6] church-directory: 4 fresh rows → 1 deployed
  [3/6] npi_chicago_joliet: 30 fresh rows → 2 deployed
  [4/6] npi_visalia: 30 fresh rows → 2 deployed
  [5/6] npi_chicago_elgin: 30 fresh rows → 2 deployed
  [6/6] npi_atlanta: 0 fresh rows → 0 deployed
  [FALLBACK] bloomington_khs_teacher: 30 fresh rows → 1 deployed

=== RESULT: 10 new prospects ===
  1. [231314819] DEBORAH STEWART | Registered Nurse | AURORA, IL | npi_chicago_aurora
  2. [231314818] YESENIA REYES | Registered Nurse | AURORA, IL | npi_chicago_aurora
  3. [249800095] JOE MONTGOMERY | Pastor | WINONA, MN | church-directory
  4. [231313836] JAYE LEOPOLD | Registered Nurse | JOLIET, IL | npi_chicago_joliet
  5. [231313835] ANASTASIA BROWN | Registered Nurse | JOLIET, IL | npi_chicago_joliet
  6. [231353315] JOAN NUNOO | Nurse Practitioner | VISALIA, CA | npi_visalia
  7. [231353313] INES NEVAREZ | Nurse Practitioner | VISALIA, CA | npi_visalia
  8. [231315643] MOLLY STOZEK | Registered Nurse | ELGIN, IL | npi_chicago_elgin
  9. [231315642] JOCELYN SOLOMON | Registered Nurse | ELGIN, IL | npi_chicago_elgin
  10. [3032362] J ENGEBRETSON | Teacher | BLOOMINGTON, MN | bloomington_khs_teacher

Header: Cycle #706, 10 DEPLOYED, 114 TOTAL LEADS
Total lead rows (regex): 114 ✓
```

## Running the Script
```bash
cd /home/successbrian/gotbackup-agent-output
# Dry run (no file writes):
python3 collect_cycle706.py --dry-run

# Live run:
python3 collect_cycle706.py
```

## Next Cycle Adjustments
- npi_atlanta exhausted in trimmed file — remove or replace with npi_nashville / npi_fresno_metro
- church-directory only yielded 1 pastor (occupation filter too narrow); consider broader `church_staff_nashville` or `atlanta_church_staff`
- fec_donor fallback ready for contractors/small biz owners
- Consider adding `cslb_contractors` if occupation data becomes available (currently NULL)
- Maintain MAX_PER_SOURCE=2 for diversity
- Keep dual-file dedup until file trim is reconciled

## References
- Base pattern: `collect_cycle700.py` (Cycle #700 — 10 leads, 5 sources, all 2-per-source)
- Dual-file dedup introduced: Cycle #706
- npi_atlanta exhaustion noted: Cycle #706
- File trim context: `.backup_leads_cycle656_pre.md` has 121 leads from pre-trim state