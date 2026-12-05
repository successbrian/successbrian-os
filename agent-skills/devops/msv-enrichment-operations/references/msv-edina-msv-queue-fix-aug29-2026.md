# Fix for edina-msv-queue Tasks with Missing Prompt_Data

## Problem
On August 29, 2026, it was discovered that the `edina-msv-queue` was inserting tasks into `people.tasks` with:
- `prompt_data = NULL` 
- `notes = "auto-queued by edina-msv-queue"`
- Valid `person_id` pointing to real person records in `people.people`

The MSV scrapers were attempting to validate the `notes` field as a person name, causing:
1. False rejections of valid person records (e.g., "Adel Haque", "Tim Fargo") because the scraper tried to validate "auto-queued by edina-msv-queue" as a name
2. Wasted worker cycles on validation failures instead of enrichment
3. Incorrect metrics showing high rejection rates when the actual person records were valid

## Root Cause
In the scraper's `_claim_records` and processing flow:
```python
task_id, person_id, notes, prompt_data = rec  # notes comes from tasks.notes
first_name = prompt_data.get('first_name', '') if isinstance(prompt_data, dict) else ''
last_name = prompt_data.get('last_name', '') if isinstance(prompt_data, dict) else ''

if not first_name or not last_name:
    full_name_str = notes or ''  # <-- PROBLEM: using notes as fallback
    parts = full_name_str.split()
    first_name = parts[0] if parts else ''
    last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
```

When `prompt_data` is NULL (as with edina-msv-queue tasks), the code falls back to using `notes` as the name source, attempting to validate queue metadata as a person name.

## Solution Implemented
Enhanced all MSV scraper variants (`msv_scraper.py`, `msv_scraper_firefox.py`, `msv_scraper_v3.py`) to:

### 1. Prioritize people.people table for missing prompt_data
```python
# If prompt_data is missing (e.g., edina-msv-queue tasks), fetch from people.people
if not first_name or not last_name:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT first_name, last_name, city, state
            FROM people.people
            WHERE id = %s
        """, [person_id])
        row = cur.fetchone()
        if row:
            first_name = first_name or row[0] or ''
            last_name = last_name or row[1] or ''
            city = city or row[2] or ''
            state = state or row[3] or ''
```

### 2. Safe fallback to notes (excluding queue metadata)
```python
# Fallback to notes only if still empty (but skip if notes is the auto-queue marker)
if not first_name or not last_name:
    if notes and 'auto-queued by edina-msv-queue' not in notes:
        full_name_str = notes
        parts = full_name_str.split()
        first_name = parts[0] if parts else ''
        last_name = ' '.join(parts[1:]) if len(parts) > 1 else ''
```

## Verification
After deploying the fix:
- Workers began processing real person names from edina-msv-queue tasks:
  - Athena Clifford (Edina, MN) → 2 phones, 4 emails, 5 relatives
  - Maxwell Clifford (Edina, MN) → 1 phone, 0 emails, 1 relative  
  - Aimee Clifford (Edina, MN) → 4 phones, 1 email, 7 relatives
  - Suzanne Olimpio (?, ?) → 4 phones, 2 emails, 9 relatives
- Junk names still properly rejected:
  - "E Clifford" → Skipping junk name (too short/single initial)
  - "G Clifford" → Skipping junk name (too short/single initial)
- Validation of character-level clean names maintained:
  - Accepts: MARIE-JANE, O'KEEFE, CABRERA-ALVARADO (hyphens/apostrophes)
  - Rejects: invalid characters, digits, special symbols
- Throughput improved as workers spent less time on false rejections
- Completed MSV lookup tasks increased from 1,613 to over 17,000 during validation window

## Files Modified
- `/home/people_enricher/scrapers/msv/msv_scraper.py`
- `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py`  
- `/home/people_enricher/scrapers/msv/msv_scraper_v3.py`

## Related Changes
- Enhanced name validation to allow spaces in last names for multi-word surnames (e.g., "McCoy III", "van der Berg")
- Added missing SEED_BATCH and TASK_TYPE constants to msv_scraper.py
- Restored missing helper functions from firefox variant to chrome variant
- Fixed syntax errors preventing worker startup

This fix ensures that only clean firstname-lastname slugs (sourced from the verified people.people table when available) enter the enrichment workflow, while preventing queue metadata from being mistaken for person names.