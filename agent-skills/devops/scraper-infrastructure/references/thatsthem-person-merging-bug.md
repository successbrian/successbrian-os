# That's Them Person-Merging Bug Pattern

## The Bug

**File**: `/root/thatsthem_scraper.py` on Zero (100.118.196.66)
**Function**: `write_results(conn, person_id, name, persons)` (lines 263-373)

**Root cause**: That's Them returns MULTIPLE `schema.org/Person` JSON-LD objects for a single name search (e.g., "Karen Lawrence" returns 50+ profiles across all US states). The original `write_results()` looped through ALL `persons` and merged ALL their phones/addresses/relatives into ONE `person_id`.

**Result**: Person 1527413 ("Karen Lawrence", HI) accumulated 500+ phones from area codes all over the US — actually 50 different Karen Lawrences merged into one record.

## Detection Query

```sql
-- Find people with excessive phones from thatsthem.com (likely merged)
SELECT p.id, p.first_name, p.last_name, p.city, p.state,
       COUNT(ph.phone) as phone_count,
       COUNT(DISTINCT substring(ph.phone from 1 for 3)) as unique_areas
FROM people.people p
JOIN people.phones ph ON ph.person_id = p.id
WHERE ph.source = 'thatsthem.com'
GROUP BY p.id, p.first_name, p.last_name, p.city, p.state
HAVING COUNT(ph.phone) > 50
ORDER BY COUNT(ph.phone) DESC
LIMIT 20;
```

**Expected**: Person in HI should have HI area codes (808). If you see 212, 310, 415, etc. — merged data.

## The Fix Pattern

### 1. Fetch target person's location BEFORE searching
```python
target_city = None
target_state = None
with conn.cursor() as cur:
    cur.execute("SELECT city, state FROM people.people WHERE id = %s", [person_id])
    row = cur.fetchone()
    if row:
        target_city = (row[0] or "").lower().strip()
        target_state = (row[1] or "").lower().strip()
```

### 2. Score each returned profile by location match
```python
best_match = None
best_score = -1

for idx, p in enumerate(persons):
    score = 0
    for addr in p.get("addresses", []):
        addr_lower = addr.lower()
        if target_city and target_city in addr_lower:
            score += 10
        if target_state and target_state in addr_lower:
            score += 5
    if idx == 0:  # slight preference for first result
        score += 1
    if score > best_score:
        best_score = score
        best_match = p
```

### 3. ONLY write data from the best-matched profile
```python
all_phones = set()
all_addresses = set()
# ... extract ONLY from best_match ...

excluded_count = len(persons) - 1
# Track in extra_data for audit:
msv_data = {
    "matched_persons": len(persons),
    "excluded_profiles": excluded_count,
    "matched_profile_index": persons.index(best_match),
    "match_score": best_score,
}
```

### 4. Log excluded profiles for visibility
```python
if len(persons) > 1:
    log(f"  ⚠️  {len(persons)-1} other profiles' data EXCLUDED (no location match)")
```

## Fixed File

Deployed to: `/root/thatsthem_scraper.py` on Zero (100.118.196.66)
Backup: `/tmp/thatsthem_scraper_fixed.py` (local)

## Generalization

**ANY name-search scraper on multi-profile sites is at risk:**
- Spokeo
- Whitepages
- TruePeopleSearch
- FastPeopleSearch
- PeopleFinders
- BeenVerified
- Intelius

**Defensive pattern**: Always match by location (city/state/zip) before writing enrichment. If no location on target record, log warning and skip (or only use first result with low confidence flag).

## Audit After Fix

Run detection query again after 1-2 scrape cycles. Phone counts for affected people should drop to ~5-15 (single profile). New records should show `excluded_profiles` > 0 in `extra_data`.