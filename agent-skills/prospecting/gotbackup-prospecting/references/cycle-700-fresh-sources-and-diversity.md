# Cycle 700 — Fresh Sources & Diversity Sequencing

## Date: 2026-08-27 | 10 NEW LEADS | 558 TOTAL

## New Untapped Sources Discovered

| Source | Profession | State | Total Rows (email) | NPs/Nurses | Notes |
|--------|-----------|-------|-------------------|------------|-------|
| npi_chicago_aurora | Nurse Practitioner | IL | 198 | 198 | Aurora IL metro, rich source |
| npi_chicago_joliet | Nurse Practitioner | IL | 194 | 194 | Joliet IL metro |
| npi_chicago_elgin | Nurse Practitioner | IL | 206 | 206 | Elgin IL metro |
| npi_visalia | Nurse Practitioner | CA | 66 | 66 | Visalia, CA Central Valley |
| church-directory | Pastor / Church Staff | MN | 7 | N/A | Winona MN; occupations: pastor, church staff, minister, etc. |

### Previously Untapped — NOT yet in leads-found.md as of cycle 700

These sources have zero entries in the leads file:
- `npi_chicago_aurora` (was NOT in source breakdown before cycle 700)
- `npi_chicago_joliet` (was NOT in source breakdown)
- `npi_chicago_elgin` (was NOT in source breakdown)
- `npi_visalia` (was NOT in source breakdown)
- `church-directory` (was NOT in source breakdown)
- `oliabo_edina_bloomington_direct_jun18|https://www.bloomington.k12.mn.us/khs/staff-directory` (teachers)

### Sources NOT suitable for Got Backup leads
- `tracey_biller:hawaii`, `tracey_biller:hot_list`, `tracey_biller:nutrition_networkers` — all have NULL occupation, can't filter by profession
- `migrated_clean:tracey_biller:*` — same issue
- `npi_clovis` — small (458 rows), lower yield; use as fallback

## Source Ordering Strategy for Professional + Geographic Diversity

Instead of exhausting one source before moving to the next (which can fill all 10 slots with
one profession), the cycle 700 script interleaves sources across professions and states:

1. npi_chicago_aurora (IL — Nurses) → cap 2
2. church-directory (MN — Pastors) → cap 2
3. npi_chicago_joliet (IL — Nurses) → cap 2
4. bloomington KHS (MN — Teachers) → cap 2
5. npi_visalia (CA — Nurses) → fill remainder

Result: 10 leads across 3 professions (Nurse, Pastor, Teacher), 3 states (IL, MN, CA),
5 different sources, zero duplicates.

## Key Parameters

- `MAX_PER_SOURCE = 2` (down from 3 in earlier cycles) — forces source diversity
- `target_count = 10`
- Dedup: SQL `NOT IN` clause against ALL existing names in leads-found.md (global set)
- Source string with pipe: `oliabo_edina_bloomington_direct_jun18|https://www.bloomington.k12.mn.us/khs/staff-directory` — safe in SQL single-quoted string literal, no escaping needed
- `ORDER BY id DESC` — gets freshest entries first
- `statement_timeout` set per-query (30-45s) to prevent runaway queries on large tables

## Dedup SQL Pattern (verified cycle 700)

```sql
-- Build NOT IN clause from all existing names (global set)
SET statement_timeout='45s';
SELECT id, first_name, last_name, city, state, occupation
FROM people.people
WHERE source = 'npi_chicago_aurora'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND primary_email IS NOT NULL
  AND occupation ILIKE '%Nurse%'
  AND ((first_name || ' ' || upper(last_name)) NOT IN ('SMITH JOHN', 'JONES JANE', ...))
ORDER BY id DESC
LIMIT 30;
```

## try_query() Helper Pattern

The cycle 700 script introduced a reusable `try_query()` helper that:
- Takes source label, occupation ILIKE pattern, existing names set, fit description
- Builds the NOT IN clause automatically via `build_notin_clause()`
- Iterates rows and applies per-source cap + global/new-name dedup
- Returns nothing (mutates all_new, new_names, per_source_count)

This eliminates the repetitive SQL template blocks used in earlier cycles.
