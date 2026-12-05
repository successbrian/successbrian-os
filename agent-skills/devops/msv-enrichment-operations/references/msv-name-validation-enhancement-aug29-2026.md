# Name Validation Enhancement for Multi-Word Last Names

## Problem
On August 29, 2026, it was discovered that the strict per-character name validation in MSV scrapers was incorrectly rejecting valid multi-word last names containing spaces, such as:
- "McCoy III" 
- "van der Berg"
- "Clifford-Jones"
- "de la Cruz"

The validation logic `all(c.isalpha() or c in \"-'\" for c in last_name)` was failing on spaces because spaces are not alphabetic and not in the allowed special characters set (`\"-'\"`).

This caused:
- False rejections of valid person records
- Reduced enrichment throughput as valid names were incorrectly filtered out
- Inaccurate metrics showing higher rejection rates than actually warranted

## Root Cause
In the scraper's validation code:
```python
# OLD (too restrictive):
if not all(c.isalpha() or c in \"-'\" for c in first_name) or not all(c.isalpha() or c in \"-'\" for c in last_name):
    _handle_msv_failure(...)
```

This validation treated the entire last_name string as a single unit to be validated character-by-character, which failed on spaces, hyphens in compound names, etc.

## Solution Implemented
Enhanced all MSV scraper variants (`msv_scraper.py`, `msv_scraper_firefox.py`, `msv_scraper_v3.py`) to:

### 1. Separate validation for first and last names with different rules
- **First name**: Strict validation - no spaces allowed (single word only)
- **Last name**: Allow spaces for multi-word surnames, but validate each part separately

### 2. Implementation
```python
# Ensure perfect firstname-lastname slugs: only letters, hyphens, apostrophes allowed
# Allow spaces in last_name (multi-word surnames like "McCoy III", "van der Berg")
def _valid_name_part(part):
    return all(c.isalpha() or c in \"-'\" for c in part)

first_valid = _valid_name_part(first_name)
last_valid = all(_valid_name_part(part) for part in last_name.split())
if not first_valid or not last_valid:
    _handle_msv_failure(conn, task_id, person_id, "Invalid characters in name", "invalid")
    print(f"{prefix}   🚫 Invalid characters in name: {full_name_str}")
    continue
```

## Verification
After deploying the enhancement:
- Multi-word last names now process correctly:
  - "John Luman McCoy III" → first_name="John" (valid), last_name="Luman McCoy III" → ["Luman", "McCoy", "III"] all valid
  - "Marie José van der Berg" → first_name="Marie" (valid), last_name="José van der Berg" → ["José", "van", "der", "Berg"] all valid
  - "Jean-Paul Sartre" → first_name="Jean-Paul" (valid - hyphen allowed), last_name="Sartre" (valid)
- Traditional validation still works:
  - First name: "John" ✓, "J0hn" ✗ (digit), "John!" ✗ (special char)
  - Last name parts: "Smith" ✓, "McCoy" ✓, "III" ✓ (Roman numerals - all letters), "O'Neil" ✓ (apostrophe allowed)
- Junk names still properly rejected via `_is_junk_name()` pre-check:
  - Single initials: "J Smith" → rejected (first name too short)
  - Obvious non-person names: "Obituaries Lloyd", "Youtube Creator" → rejected
- Character-level protection maintained:
  - Special characters: "John@Smith" ✗, "McCoy#1" ✗
  - Numbers in wrong places: "John 2Smith" ✗ (first name would be "John 2" → invalid)

## Impact
- Increased throughput by reducing false rejections of valid multi-word surnames
- Improved accuracy of enrichment metrics
- Better handling of international and compound surnames
- Maintained protection against business names, junk, and malformed entries
- Preserved the core requirement: only clean firstname-lastname slugs enter workflow

## Files Modified
- `/home/people_enricher/scrapers/msv/msv_scraper.py`
- `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py`  
- `/home/people_enricher/scrapers/msv/msv_scraper_v3.py`

## Related Changes
- Fixed missing prompt_data handling for edina-msv-queue tasks by fetching from people.people table
- Added missing SEED_BATCH and TASK_TYPE constants to msv_scraper.py
- Restored missing helper functions from firefox variant to chrome variant
- Fixed syntax errors preventing worker startup

This enhancement ensures that the validation logic properly distinguishes between invalid characters (digits, special symbols) and legitimate name variations (spaces in multi-word surnames, hyphens, apostrophes) while maintaining strict requirements for clean firstname-lastname slugs.