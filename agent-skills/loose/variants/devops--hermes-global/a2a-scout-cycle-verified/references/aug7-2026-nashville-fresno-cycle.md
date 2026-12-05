# Aug 7, 2026 — Nashville Search Cycle for Fresno Metro

## Cycle Summary
- Agent: `oliabo-nashville`
- Target: Fresno metro + 75-mile radius (Fresno, Clovis, Madera, Visalia, Tulare, Hanford)
- Event: Dream Big Fresno — Aug 15, 2026
- Same-day competitor: Women's Wellness & Wealth Expo & Retreat (Atlanta, GA)

## Pipeline State After Cycle
| Metric | Count |
|--------|-------|
| Total `oliabo_nashville` pipeline | 8,442 |
| CA-only leads | 8,442 |
| New leads inserted | 2 |
| Existing orphaned leads linked | 2,695 |
| NPI providers checked | 1,858 |

## Key Learnings

### 1. Pipeline Insert Trigger Forces `suspect`
The `validate_pipeline_insert` trigger on `people.pipelines` intercepts inserts
with status `prospect`, `engaged_prospect`, `customer`, or `distributor` and:
- Forces `status := 'suspect'`
- Sets `lead_score := 0`
- Writes a violation row to `oliabo.pipeline_violations`

**Fix:** Use `status='suspect'` for initial pipeline insertion. This is the
correct state for fresh leads that have not yet engaged.

### 2. NPI API Returns ALL CAPS Names
The NPI Registry `basic.first_name` and `basic.last_name` fields are frequently
uppercase (e.g., `"STEPHEN ALBRACHT"`, `"JENNIFER LEE"`). Inserting these
directly creates entries that look like duplicates of existing title-case records.

**Fix:** Apply title-case conversion before insert:
```python
def to_title(s):
    if s.isupper():
        return s.title()
    return s
```

### 3. Orphaned Lead Reconciliation
Prior cycles had inserted 5,259 `nashville_search` records into `people.people`
but only 5,745 had pipeline links. The gap (4088 records) were orphaned leads
with no pipeline membership.

**Fix:** Run reconciliation before new discovery:
```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
SELECT p.id, 'oliabo_nashville', 'suspect'
FROM people.people p
WHERE p.source = 'nashville_search'
  AND p.city IS NOT NULL AND p.city != ''
  AND p.state = 'CA'
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville'
  );
```

### 4. Direct Site Visit Lead Extraction
Web search returned local Fresno wellness businesses with public emails:
- `jesse@fresnofitnesstrainer.com` — Jesse Pichardo, Personal Trainer
- `lisa@ruscatherapy.com` — Lisa Rusca, Therapist

These were extracted via `curl` + email regex on business homepages, then
inserted directly as `suspect` leads with `lead_score=60`.

## A2A Hub
- Hub reachable at `http://100.118.196.66:18087`
- `oliabo-nashville` registered and active
- 0 pending messages
- Reports delivered to `altair` and `meghan-alpha` via `message/send` with
  top-level `message` param and `from` sender field

## Event Intelligence
- Dream Big Fresno confirmed for Aug 15, 2026
- Atlanta same-day competitor confirmed
- No upcoming Nashville events
