# Aug 14, 2026 — Fresno Metro NPI Discovery Cycle

## Event
Dream Big Fresno — Saturday, August 15, 2026. Joe Morton (COO) speaking.

## Objective
Run Oliabo Atlanta search cycle for Fresno metro. Discover healthcare providers via NPI Registry API and insert into `people_unified.people` with `source='atlanta_search'`, `pipeline='oliabo_atlanta'`.

## Cities (75-mile radius)
Fresno, Clovis, Madera, Visalia, Tulare, Hanford.

## Taxonomies Queried
chiropractor, dietitian, nutritionist, massage therapist, acupuncturist, physical therapist, occupational therapist, nurse practitioner, registered nurse, licensed practical nurse, psychologist, social worker, midwife, pharmacist, optometrist.

## Execution Log

### Run 1: urllib + no URL encoding
- **Result:** 0 inserts.
- **Failure:** Multi-word taxonomies (`massage therapist`, `physical therapist`, etc.) returned HTTP 400: `URL can't contain control characters`.
- **Root cause:** `urllib.request.urlopen` with raw spaces in query string. Also hit `module 'urllib' has no attribute 'request'` because only `import urllib` was used.

### Run 2: curl + URL encoding, no city filter
- **Result:** 4,513 providers discovered, 262 inserted.
- **Failure:** 262 leads had cities outside target area (San Diego, LA, Bakersfield, Chicago, etc.).
- **Root cause:** NPI API `city=` parameter is a hint, not a strict filter. LOCATION addresses can be anywhere in CA (or beyond).

### Run 3: curl + URL encoding + strict city whitelist
- **Result:** 4,513 providers discovered, 35 inserted into target cities.
- **Success:** All inserted leads have LOCATION city in `{Fresno, Clovis, Madera, Visalia, Tulare, Hanford}`.

## Cleanup of Contaminated Inserts (Run 2)

Attempted DELETE of 262 bad leads. Blocked by FK constraints:
- `people.phones.person_id` → `people.people.id`
- `people.pipelines.phone_id` → `people.phones.id`
- `DELETE` hung indefinitely due to `AccessShareLock` held by enrichment workers.

**Resolution:** Marked contaminated rows as `status='dormant'` instead of deleting. This:
- Avoids FK cascade checks
- Avoids lock contention
- Is idempotent

Final state: 151 marked dormant in first batch, 111 in second batch. All 262 bad rows isolated.

## Pipeline State at End of Cycle

| Metric | Count |
|--------|-------|
| Pipeline total | 29,025 |
| CA only | 29,006 |
| Wellness leads (CA) | 227 |
| High-score (≥50) | 4,385 |
| New this cycle | 35 |

## A2A Hub
Reports delivered successfully to `altair` and `meghan-alpha`.

## Lessons

1. **Always URL-encode NPI queries.** Multi-word taxonomies are the norm, not the exception.
2. **City whitelist is mandatory.** The NPI API does not honor city filters strictly.
3. **Temp tables across subprocesses don't work.** Use row-by-row inserts for small batches (<500) or a single psycopg2 connection for bulk.
4. **DELETE is dangerous on hot tables.** Use `status='dormant'` for cleanup when enrichment workers may hold locks.
