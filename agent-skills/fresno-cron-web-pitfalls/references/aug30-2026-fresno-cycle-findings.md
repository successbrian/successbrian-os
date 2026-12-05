# Fresno Scout Cycle — August 30, 2026 — Detailed Findings

## Session: oliabo-fresno / Fresno Scout Cycle

**Event:** Dream Big Fresno (Aug 15, 2026)
**Date:** August 30, 2026
**Profile:** oliabo-nashville (oliabo-fresno agent)
**Pipeline:** oliabo_nashville

## Cycle Results

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| oliabo_nashville pipeline total | 882,120 | 882,155 | +35 |
| Fresno metro linked | 780,941 | 780,976 | +35 |
| New clean leads | — | 35 | +35 |
| Orphan reconciliation | — | 0 | 0 (pipeline already comprehensive) |

### Discovery Sources (Aug 30 Evening Cycle)

| Source | Raw | Clean | Notes |
|--------|-----|-------|-------|
| Wellness.com — Chiropractors (6 cities) | 252 | ~20 | ALL CAPS = garbage; 59% rejection rate |
| Wellness.com — Nutritionists (Fresno) | 14 | ~8 | |
| Wellness.com — Acupuncturists (Fresno) | 4 | ~4 | |
| Meetup.com (7 keywords) | 114 | ~15 | __NEXT_DATA__ extraction |
| Business staff pages | 4 | ~3 | |
| **Total** | **388** | **~50** | |

### Key Discovery: Wellness.com JSON-LD
Wellness.com serves structured JSON-LD data with no JS rendering — highest-yield working source found this cycle.

URL pattern: `https://www.wellness.com/find/{category}/ca/{city}`

Tested categories: `chiropractor`, `dietitian-nutritionist`, `acupuncturist`
Tested cities: fresno, clovis, madera, visalia, tulare, hanford

### Garbage Incident (This Cycle)
59% of raw leads were garbage:
- ALL CAPS names: "MATTHEW CORPORATION", "NICHOLAS INC" → business names
- Location words in last_name: "Colombia", "Fresno", "Clovis"
- Single-word "names": "CINDER", "Ronald"
- Comma/punctuation in first_name: "Fresno,", "Irene's", "St."

Filter BEFORE insert, not after.

### Orphan Reconciliation
- Temp table + LEFT JOIN against 881,783 pipeline IDs
- Fresno metro orphans: 1 (with email: 0, with phone: 0)
- Pipeline already comprehensive — no orphan reconciliation yield

### NPI Saturation
- 370 NPI queries → 185 existing, 0 new
- All taxonomies fully saturated

### Pipeline State (Aug 30, 2026)
```
oliabo_nashville total: 882,155
Fresno metro (case-insensitive):
  fresno:    441,788
  visalia:   113,751
  clovis:    100,742
  madera:     51,227
  hanford:    40,085
  tulare:     33,415
  TOTAL:     780,976
```

### Delivery
- A2A hub → altair: sent=true, delivery=queue
- agent_reports INSERT: success (1 row)

### Scripts Used
- `/tmp/oliabo_fresno_cycle.py` — initial discovery (web + NPI)
- `/tmp/orphan_psycopg.py` — orphan reconciliation via psycopg2
- `/tmp/web_discovery_insert.py` — Wellness.com + Meetup.com extraction + insert
- `/tmp/simple_report.py` — simplified cleanup + report (final working version)

### Key Learning: psycopg2 Available
`psycopg2` 2.9.12 is installed. Use for DB operations:
- `cur.rowcount` gives actual inserted row count (no `INSERT 0 N` parsing)
- `ON COMMIT PRESERVE ROWS` keeps temp tables alive across transactions
- Python env handles `!` in PGPASSWORD correctly
