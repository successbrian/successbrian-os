# NPI Saturation Update — Aug 31, 2026

## Aug 31 Findings vs. Prior Skill Assertions

### Saturation Was Over-Stated (Aug 31, 2026)

The skill states NPI edge taxonomies (16 subspecialties) are "FULLY EXHAUSTED" as of Aug 31 morning, and that counselor categories were producing ~2,037 leads on Aug 28. **Both claims need correction.**

**Aug 31 saturation check results** (6 cities × 5 taxonomies = 30 queries, 1,886 providers fetched):

| Taxonomy | New Leads | Notes |
|----------|----------:|-------|
| Athletic trainer | 182 | Largest single source this cycle |
| Counselor (+ addiction/mental health) | 89 | Still yielding |
| Massage therapist | 59 | |
| Health educator | 21 | |
| Optometrist | 12 | |
| **TOTAL** | **363** | **19.2% new rate** |

**Key finding:** The skill's Aug 27 notes say counselor categories returned 2,037 leads and are described as the "largest under-crawled segment." But the Aug 31 cycle still found 89 counselors across 6 cities — counselors are **NOT** exhausted. Athletic trainers are the dominant new-yielding taxonomy (182 new this cycle), not counselors.

### NPI Dedup Set Loading Is Source-Specific (Critical)

When loading the existing NPI dedup set for saturation checking, use **source-filtered query** (fast):

```sql
-- ✅ FAST: source-filtered, returns ~12K rows in <2s
SELECT extra_data->>'npi' FROM people.people
WHERE source = 'atlanta_search' AND extra_data ? 'npi';

-- ❌ SLOW on 200M+ row table (times out)
SELECT extra_data->>'npi' FROM people.people
WHERE state = 'CA' AND extra_data ? 'npi';
```

The `atlanta_search` source alone has ~12K NPIs in the dedup set. Running the full-state query hangs.

## Pipeline Metrics (Aug 31, 2026)

| Metric | Count |
|--------|------:|
| `oliabo_atlanta` pipeline total | 883,220 |
| Fresno metro (6 cities) | 785,221 |
| GA leads in `oliabo_atlanta` | 53 |
| `lead` table (`people_unified.lead`) | 1,414 |
| `people.people` with source=`atlanta_search` (CA) | 34,631 |

**Fresno metro city breakdown:**
- Fresno: 444,733
- Visalia: 113,842
- Clovis: 101,816
- Madera: 51,296
- Hanford: 40,104
- Tulare: 33,430

## Active Taxonomy Yield Rankings (Aug 31)

Not all edge taxonomies are equally depleted. Current yield ranking for the 6-city metro:

1. **Athletic trainer** — highest yield, consistently 80-100 new per cycle
2. **Counselor** — still yielding (~89 new this cycle), not exhausted
3. **Massage therapist** — moderate yield (~59 new), varies by city
4. **Health educator** — low but consistent (~21 new)
5. **Optometrist** — nearly exhausted (only Tulare/Hanford pockets remain)

## Session Data

- **Date:** Aug 31, 2026 (prior cycle Aug 27)
- **Agent:** oliabo-atlanta (Fresno metro discovery for Dream Big Fresno)
- **Method:** 30 NPI API queries via ThreadPoolExecutor(6), source-filtered dedup
- **Result:** 363 new leads inserted, 326 into `people.people` (via lead table INSERT), 5 into `lead` table (web discovery)
