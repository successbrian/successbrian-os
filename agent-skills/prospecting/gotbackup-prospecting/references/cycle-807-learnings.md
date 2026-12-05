# Cycle #807 Learnings (2026-08-29)

## Session Summary
- **Cycle:** #807 (heartbeat)
- **Net new leads:** 8 (10 researched, 2 already present from cycle 806)
- **Total leads after cycle:** 679
- **Sources used:** 6 sources, 10 prospects

## Sources Queried & Fresh Counts

| Source | Fresh Available | Prospects Taken |
|--------|----------------|-----------------|
| `npi_nashville_Nurse_Practitioner` | 5,906 | 3 (TN nurses/NPs) |
| `npi_individual_minneapolis` | 542 | 2 (MN midwives - specialty from extra_data) |
| `cslb_contractors` | 21,898 | 2 (CA contractors with email) |
| `church_staff_nashville` | 5 | 1 (TN minister) |
| `district112_schools` | 33 | 1 (MN school staff) |
| `fastexpert_realtor` | 642 | 1 (IL real estate agent) |

**Total:** 10 prospects researched

## Key Technical Findings

### 1. Lead Entry Format Reality Check
The skill documents **4-pipe prefix (`||||`)** but the actual `leads-found.md` uses **3-pipe prefix (`|||`)** for lead entries:
- Header: 6-pipe (`||||||`)
- Lead entries: 3-pipe (`|||`) — *this is what grep-based counting scripts actually match*
- Footer: custom format

**Implication:** When building lead rows programmatically, use `|||` prefix to match existing file format.

### 2. Duplicate Prevention
Two IDs were duplicated in the file after manual reconstruction:
- `231300139` (Justin Gung, church_staff_nashville) — appeared twice
- `3029936` (Dave Farrell, district112_schools) — appeared twice

**Root cause:** The file update logic inserted new lead rows at the top, but the same IDs already existed deeper in the file from cycle 806.

**Fix applied:** Post-hoc deduplication by scanning all `|||` lines and removing second occurrence of each duplicate ID.

**Prevention:** Before writing, scan existing file for all deployed IDs and exclude them from new batch.

### 3. Query Performance — Temp Table vs Direct Queries
- **Temp table approach** (used in cycle807_find_leads.py): Creates `_deployed_ids` temp table with 674 IDs, then `NOT IN (SELECT id FROM _deployed_ids)` in each query. **Result: Query timed out on `npi_individual_minneapolis`** (JSONB `extra_data->>'specialty'` scan is slow with temp table join).
- **Direct inline approach** (worked): Query each source individually with `p.id NOT IN (id1, id2, ...)` using a Python tuple. **Result: All 6 sources queried in <1 second total.**

**Recommendation:** For the deployed-ids exclusion, use a Python tuple with `NOT IN %s` parameterized query, or build the `NOT IN (id1, id2, ...)` clause directly in SQL. Avoid temp table for this scale.

### 4. npi_individual_minneapolis — Specialty in extra_data
This source stores profession in `extra_data->>'specialty'` (JSONB), not `occupation` column.
- Query must use: `(p.extra_data->>'specialty') ILIKE '%nurse%' OR ...`
- Display occupation should use the specialty value
- Names are stored UPPERCASE in this source

### 5. church_staff_nashville — Name Prefix Issue
One prospect (`231204110`, "Rev. Ashley Buchanan") had `first_name = 'Rev. Ashley'` in DB.
- Verification failed because expected `first_name = 'Ashley'`
- **Fix:** Use the next clean prospect (`231300139`, "Justin Gung", Ministerial Staff)

### 6. district112_schools — Garbage Name Filter
First result (`3029922`) had garbage name (filtered by token list).
- Second result (`3029936`, "Dave Farrell") was clean
- **Note:** `3029945` (Yvette Scanlon) was already deployed from cycle 1

### 7. Verification Script is Source of Truth
The official verification script (`verify_leads_file_consistency.py`) validates:
- Header count == Footer count == Actual lead row count
- No duplicate IDs
- Format consistency

**Always run it after any file modification.** Exit 0 = consistent.

## Effective Workflow for Future Cycles

```python
# 1. Load existing deployed IDs from leads-found.md + existing_ids.txt
deployed_ids = get_deployed_ids(content) | set(existing_ids_file)

# 2. Query each source with NOT IN tuple (not temp table)
cur.execute("""
    SELECT id, first_name, last_name, occupation, city, state, source, primary_email
    FROM people.people p
    WHERE p.source = %s
      AND p.id NOT IN %s
      AND filters...
    ORDER BY p.id DESC LIMIT %s
""", (source, tuple(deployed_ids), limit))

# 3. Verify each prospect against DB (name + source match)
# 4. Filter garbage names
# 5. Build lead rows with ||| prefix
# 6. Update file: new header + new rows + existing content + new footer
# 7. Run official verification script
```

## Files Modified This Cycle
- `leads-found.md` — +8 net new leads (679 total)
- `existing_ids.txt` — +1 new ID appended (231300139; other 9 already present)
- `last_processed_id.txt` — updated to 240494920
- `cycle807_find_leads.py` — script (syntax OK, functions work, but timed out on temp table)
- `cycle807_output.json` — 9 prospects (Rev. Ashley failed verification)
- `cycle807_apply.py` — apply script (minimal, documents the cycle)

## Source Diversity Progress
Cycle #807 continued multi-source rotation:
- ✅ Nurses (npi_nashville_Nurse_Practitioner)
- ✅ Midwives (npi_individual_minneapolis — NEW source for Got Backup)
- ✅ Contractors (cslb_contractors)
- ✅ Ministry (church_staff_nashville)
- ✅ School Staff (district112_schools)
- ✅ Real Estate (fastexpert_realtor)

Good profession coverage across healthcare, trades, ministry, education, real estate.