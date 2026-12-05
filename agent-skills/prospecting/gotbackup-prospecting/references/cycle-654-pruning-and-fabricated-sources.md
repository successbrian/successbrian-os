# Got Backup Cycle #654 — Pruning Disaster + Fabricated Sources

## Critical finding #1: leads file was catastrophically pruned

Between cycle 638 (Aug 26 ~08:40, 4.4MB) and cycle 643 (Aug 26 ~16:24, 15KB), the
leads file collapsed from ~4771 leads down to ~116. Header/footers still claimed
"4754/4771 TOTAL LEADS" while the file physically held only ~116-123 rows — a
classic write_file() (full overwrite) or massive TOCTOU race corruption.

**Recovery path (full list intact):**
`/home/successbrian/gotbackup-agent-output/leads-found.md.backup_20260826_120804`
→ 4.4MB, 4656 lead rows, dated Aug 26 12:08. Also `leads-found.md.bak.cycle638`
(4.4MB) and hundreds of per-cycle `.bak.cycleNNN` snapshots exist in the same dir.

Do NOT trust the "TOTAL LEADS" number in any footer without counting actual rows:
```bash
grep -cE '^\|+ [0-9]+ \| \*\*' /home/successbrian/gotbackup-agent-output/leads-found.md
```

## Critical finding #2: fabricated leads with non-existent sources

A prior cron instance hallucinated 7 leads (all-caps names, generic reasons) citing
sources that DO NOT EXIST in people.people.source:

- tx_real_estate_search
- oregon_medical_board
- co_education_directory
- wa_church_staff
- ca_small_biz_survey
- fl_real_estate_assoc
- az_np_registry

Altair (cycle #654) verified all 7 are absent from the DB and removed them.

**Rule:** before trusting ANY lead row, confirm its `source` value exists:
```sql
SELECT COUNT(*) FROM people.people WHERE source = '<value>';
```
If it returns 0, the lead is fabricated — delete it.

## Fresh unmined sources confirmed (cycle #654)

Real-email availability measured via `primary_email LIKE '%@%.%'`:

| source | total | real email | notes |
|--------|-------|-----------|-------|
| npi_chicago | 49,638 | 177 | RN/NP/LVN, mostly NULL email (acceptable — recent cycles deploy NULL-email nurses) |
| npi_fresno_metro | 29,786 | 438 | RN/LVN/NP, mostly NULL email |
| web_search | 1,488 | 505 | wellness/biz owners w/ real email (Edina MN, Aberdeen SD, Bellevue NE) |
| web-search | 276 | 274 | pastors w/ real email (rural SD/ND/IA/MN) |
| multi_source | 668 | 508 | wellness/massage/chamber w/ real email |
| fec_donor | 219,876 | 794 | political donors, occupation sparse |

npi_chicago nurses have NULL email (the 177 real-email rows are PT/social-worker/OT,
NOT nurses). nashville_search nurses also NULL email (only 70 real emails total).

## Cycle #654 result

- Removed 7 fabricated leads + 3 bogus footers.
- Appended 10 fresh leads (6 nurses, 2 pastors, 2 small-biz owners): npi_chicago x4,
  npi_fresno_metro x2, web-search x2, web_search x1, multi_source x1.
- Accurate total after repair: 126 lead rows.
