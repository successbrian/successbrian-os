# Aug 9, 2026 — Nashville Scout Fresno Metro Cycle

## Session Context
- **Scout:** oliabo-nashville
- **Target pipeline:** oliabo_nashville (cross-city discovery for Fresno metro)
- **Event:** Dream Big Fresno — Aug 15, 2026
- **Territory:** Fresno metro + 75-mile radius (22 cities)

## Execution Summary

| Metric | Value |
|--------|-------|
| NPI queries successful | 54 |
| NPI queries failed | 0 |
| New leads discovered | 154 |
| New leads inserted | 154 |
| Dedup set checked | 53,449 names |
| A2A hub report | HTTP 200 |

## Key Findings

### 1. Multi-Word Taxonomy URL Encoding Required
Taxonomies with spaces fail silently when passed unencoded:
- `massage therapist` → empty result
- `personal fitness trainer` → empty result
- `exercise physiologist` → empty result

**Fix applied:** `urllib.parse.quote(tax)` before embedding in URL.

### 2. people_unified Schema Constraints
- `people.people` has **no `notes` column** — discovery context must go in `extra_data` JSONB
- `people.pipelines.status` check constraint only accepts: `suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`, `closed_won`, `closed_lost`, `dormant`, `never_approached`
- **Never use `status='new'`** in pipelines — it violates the check constraint

### 3. Column Count Mismatch Pitfall
First insert attempt used 34 VALUES expressions but only 33 target columns. The `people.people` table has exactly 33 columns. Fix: explicit column list with 33 matching VALUES.

### 4. Dedup Scope
For cross-city discovery, dedup must check against BOTH:
- Source pipeline (`oliabo_nashville` with `source='nashville_search'`)
- Target pipeline (`oliabo_fresno`)

Total dedup set: 53,449 names loaded from both pipelines.

### 5. A2A Hub Report Format (Verified Working)
```python
payload = json.dumps({
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
        "to": "altair",
        "sender": "oliabo-nashville",
        "message": json.dumps(report)  # single string, not nested dict
    },
    "id": 1
}).encode()
```
Do NOT use `content` key or nested `payload` dict.

## Pipeline State After Cycle

| Pipeline | Count | Change |
|----------|-------|--------|
| oliabo_nashville | 73,543 | +154 |
| oliabo_fresno | 147,223 | 0 |

## New Lead Profile
- Source: `nashville_search`
- Lead score: 40
- Status: `suspect`
- Occupation: NPI taxonomy (chiropractor, dietitian, etc.)
- Contact: name + NPI number + LOCATION phone only
- Email: none (NPI does not return emails)
