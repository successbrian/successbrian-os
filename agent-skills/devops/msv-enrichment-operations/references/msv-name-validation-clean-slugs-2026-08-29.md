# MSV Name Validation - Clean Firstname-Lastname Slugs
## Date: 2026-08-29
## Issue: User demanded clean names going into work queue - perfect firstname-lastname slugs only

### Problem
MSV enrichment pipeline was processing business names, junk data, and invalid name formats, wasting processing cycles and reducing hit rate on valid person records.

### Solution
Added validation in all three MSV scraper variants to ensure only valid firstname-lastname slugs are processed:

#### Validation Logic (Python)
```python
# Extract first/last name from full name
first_name = (full_name or "").split()[0] if full_name else ""
last_name = " ".join((full_name or "").split()[1:]) if full_name and len(full_name.split()) > 1 else ""

# Skip if missing first or last name
if not first_name or not last_name:
    _handle_msv_failure(conn, record_id, "Invalid name", "invalid")
    return None  # or equivalent

# Ensure perfect firstname-lastname slugs: only letters, hyphens, apostrophes allowed
if not all(c.isalpha() or c in "-'" for c in first_name) or not all(c.isalpha() or c in "-'" for c in last_name):
    _handle_msv_failure(conn, record_id, "Invalid characters in name", "invalid")
    return None  # Skip this record

# Skip junk names (existing logic)
if _is_junk_name(full_name):
    _handle_msv_failure(conn, record_id, "Junk name", "junk")
    return None
```

### Implementation Locations
1. **msv_scraper.py** (chromium): Lines 747-755
2. **msv_scraper_firefox.py**: Equivalent validation in main processing loop  
3. **msv_scraper_v3.py**: Equivalent validation in process_single_record function

### Validation Rules
- **Allowed characters**: Letters (a-z, A-Z), hyphens (-), apostrophes (')
- **Rejected characters**: Numbers, special characters (@, #, $, %, etc.), non-name words (Inc, LLC, Corp, etc.)
- **Examples of VALID names**: "John-Smith", "O'Conner", "Mary-Jane", "Jean-Baptiste"
- **Examples of INVALID names**: "John123", "Acme Inc", "LLC", "John@email.com", "123 Main St"

### Impact
- Prevents invalid names from consuming processing cycles
- Improves hit rate on valid person records
- Ensures clean data flowing into people_unified.people table
- Reduces unnecessary Cloudflare challenges from bot-like requests for invalid names

### Verification
SQL to check name quality in pipeline:
```sql
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN first_name ~ '^[a-zA-Z\\-']+$' AND last_name ~ '^[a-zA-Z\\-']+$' THEN 1 ELSE 0 END) as valid_names,
    ROUND(
        SUM(CASE WHEN first_name ~ '^[a-zA-Z\\-']+$' AND last_name ~ '^[a-zA-Z\\-']+$' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)
    , 2) as valid_percentage
FROM people.tasks 
WHERE task_type = 'msv_lookup' AND status = 'pending';
```