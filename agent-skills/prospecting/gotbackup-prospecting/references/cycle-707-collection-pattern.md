# Got Backup Cycle #707 Collection Pattern Reference

## Overview
Cycle #707 (2026-08-27) ran as a straight clone-and-bump of `collect_cycle706.py` (cycle #, file refs, JSON output path, header text). 10 fresh leads deployed from 5 sources. Total: 114 → 124.

## What Worked
- **Clone-and-bump pattern** held up. Only three edits needed: cycle number (706→707), output JSON filename, header text. No SQL or dedup logic touched.
- **Dual-file dedup** continues to gate against the trim-backup file. 228 unique names tracked.
- **5/6 primary sources still yielding 2 leads each.** MAX_PER_SOURCE=2 cap honored.
- **Fallback teacher source closed the gap.** npi_atlanta went 0; bloomington KHS teachers (2 of 2) made up the difference.

## Source Yield Comparison (Cycle #706 → #707)
| Source | #706 yield | #707 yield | Notes |
|--------|-----------|-----------|-------|
| npi_chicago_aurora | 2 | 2 | stable |
| church-directory | 1 | 0 | **DROPPED — yield volatile** |
| npi_chicago_joliet | 2 | 2 | stable |
| npi_visalia | 2 | 2 | stable |
| npi_chicago_elgin | 2 | 2 | stable |
| npi_atlanta | 0 | 0 | **confirmed dry — keep 0 in queue** |
| bloomington_khs_teacher (fallback) | 1 | 2 | took the pastor slot |

## Key Change for #708
- **Replace church-directory with `church_staff_nashville`** (22 prospects, distinct from atlanta_church_staff). Occupation filter: `%church%` OR `%staff%` is more permissive than the pastor filter that yielded 1 in #706 and 0 in #707.
- Keep all other sources unchanged. The 5 NPI sources are still pulling 30 fresh rows each; the dedup set eats most of them but the ID stream is alive.

## Cycle #707 Results
```
=== RESULT: 10 new prospects ===
  1. [231314817] CATHY MONTGOMERY | Registered Nurse | AURORA, IL | npi_chicago_aurora
  2. [231314816] KARLA LEWIS | Registered Nurse | AURORA, IL | npi_chicago_aurora
  3. [231313834] JOAN BRNCICH | Registered Nurse | JOLIET, IL | npi_chicago_joliet
  4. [231313833] AMY BOHLAND | Registered Nurse | JOLIET, IL | npi_chicago_joliet
  5. [231353300] LILIANA MELENDEZ | Nurse Practitioner | VISALIA, CA | npi_visalia
  6. [231353299] OMAR MEJIA | Nurse Practitioner | VISALIA, CA | npi_visalia
  7. [231315641] BEATRICE SISSON | Registered Nurse | ELGIN, IL | npi_chicago_elgin
  8. [231315640] DAVID SACHS | Registered Nurse | ELGIN, IL | npi_chicago_elgin
  9. [3032361] J ELBERT | Teacher | BLOOMINGTON, MN | bloomington_khs_teacher
  10. [3032360] J EGGINK | Teacher | BLOOMINGTON, MN | bloomington_khs_teacher
Header: Cycle #707, 10 DEPLOYED, 124 TOTAL LEADS
```

## Pitfalls Confirmed in #707
1. **church-directory is unreliable.** Two consecutive cycles yielded 1 then 0. The pastor filter is too narrow for the source's mixed church-staff data. Drop it from the active queue.
2. **bloomington_khs_teacher names are short.** "J ELBERT", "J EGGINK" — these are last-initial-first-name patterns that the dedup regex `\*\*([^*]+?)\*\*` captures correctly, but the dedup set is keyed on full uppercase string, so the short names still dedupe properly. No change needed, just be aware.
3. **ID stream is alive.** All 5 active NPI sources returned exactly 30 fresh rows (the LIMIT 30 cap), meaning the underlying DB is still being fed by upstream NPI scrapers. Don't rotate sources just yet — let MAX_PER_SOURCE=2 do the work.

## Migration Recipe for #708
```bash
cd /home/successbrian/gotbackup-agent-output
cp collect_cycle707.py collect_cycle708.py
sed -i 's/707/708/g; s/cycle707_output.json/cycle708_output.json/g; s/Cycle #707/Cycle #708/g; s/Heartbeat #707/Heartbeat #708/g' collect_cycle708.py
# Manual: replace church-directory block (lines ~199-246) with church_staff_nashville source
# Occupation filter: '%church%' OR '%staff%'
python3 collect_cycle708.py --dry-run  # always dry-run first
python3 collect_cycle708.py             # live run
```

## File Safety
- Backup created: `leads-found.md.bak.before_cycle707` (90,566 bytes — same as the live file, zero drift)
- Output JSON: `cycle707_output.json` (10 leads, full audit trail)
- Script: `collect_cycle707.py` (22,960 bytes — same template as 706)

## References
- Base: `collect_cycle706.py` (Cycle #706 — first cycle using dual-file dedup)
- Cycle #707: pure copy with cycle # bumped; no SQL/dedup changes
- Predecessor ref: `references/cycle-706-collection-pattern.md`
- Dedup mechanism: `references/cycle-706-dual-file-dedup-pattern.md`
