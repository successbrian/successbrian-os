# Aug 31 NPI Saturation Results — fresno-npi-cycle

## Aug 31 Saturation Check (30 queries × 6 cities × 5 taxonomies)

**Key finding:** NPI is NOT exhausted. 363 new leads found from 1,886 fetched (19.2% new rate).

| Taxonomy | Fetched | Existing | New | % New |
|----------|--------:|--------:|----:|------:|
| Athletic trainer | 186 | 4 | **182** | 98% |
| Counselor | 1,334 | 1,245 | **89** | 7% |
| Massage therapist | 110 | 51 | **59** | 54% |
| Health educator | 195 | 174 | **21** | 11% |
| Optometrist | 61 | 49 | **12** | 20% |
| **TOTAL** | **1,886** | **1,523** | **363** | **19.2%** |

### Per-City Breakdown (selected cities with new leads)

| City | Taxonomy | Fetched | Existing | New |
|------|----------|--------:|--------:|----:|
| Fresno | Athletic trainer | 123 | 21 | 102 |
| Fresno | Counselor | 200 | 188 | 12 |
| Fresno | Massage therapist | 62 | 3 | 59 |
| Fresno | Health educator | 25 | 24 | 1 |
| Clovis | Athletic trainer | 31 | 6 | 25 |
| Clovis | Counselor | 200 | 180 | 20 |
| Clovis | Massage therapist | 24 | 0 | 24 |
| Visalia | Athletic trainer | 26 | 7 | 19 |
| Visalia | Counselor | 200 | 190 | 10 |
| Tulare | Counselor | 145 | 126 | 19 |
| Tulare | Athletic trainer | 8 | 1 | 7 |
| Hanford | Massage therapist | 9 | 1 | 8 |
| Hanford | Counselor | 200 | 187 | 13 |

### Saturation Status

| Signal | Value | Interpretation |
|--------|-------|----------------|
| Dup rate | 80.8% | Active — NOT exhausted |
| Athletic trainer new rate | 98% | Fresh under-crawled segment |
| Counselor new rate | 7% | Heavily crawled but still yielding |
| Massage therapist new rate | 54% | Under-crawled in smaller cities |

## Corrections to Prior Skill Claims

1. **"Counselors are near-exhausted"** — INCORRECT. Counselors still yielded 89 new (7% new rate across 6 cities). Not exhausted.
2. **"Athletic trainers are minor"** — INCORRECT. Athletic trainers returned 182 new (50% of all new this cycle). Include in every saturation check.
3. **"NPI fully saturated Aug 31 morning"** — INCORRECT. The Aug 31 morning skill note claimed NPI was exhausted. Fresh testing disproves this.

## Actionable: Include Athletic Trainers in Every Cycle

Athletic trainers (ATC) are the highest-yield edge taxonomy for Fresno metro. Always include in saturation checks:
```
TEST_TAX = ["counselor", "athletic trainer", "health educator", "optometrist", "massage therapist"]
```

## Pipeline Metrics (Aug 31, 2026)

| Metric | Count |
|--------|------:|
| oliabo_atlanta total | 883,220 |
| Fresno metro (6 cities) | 785,221 |
| GA leads in oliabo_atlanta | 53 |
| lead table (lean) | 1,414 |

## Dedup Set Loading (Aug 31)

Source-filtered loading is FAST:
```sql
-- 12,676 NPIs loaded in <2s
SELECT extra_data->>'npi' FROM people.people
WHERE source = 'atlanta_search' AND extra_data ? 'npi'
LIMIT 50000;
```

## Scripts

- `/tmp/fresno_cycle_aug31.py` — main cycle (NPI + web + orphan)
- `/tmp/fresno_web_extract.py` — HTML extraction (massagetherapyfresno, bluemoonyoga)
