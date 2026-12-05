# Health Scout NAME_STOP Case-Sensitivity Bug Fix

## Bug Summary
Critical validation bug discovered Sep 16 2026: `clean_name()` function accepted capitalized placeholder names that should have been rejected.

## Root Cause
The `NAME_STOP` set contains all-lowercase entries (e.g., `'inflammation'`). The validation check was:
```python
if first in NAME_STOP or last in NAME_STOP: return False
```
This performed an exact string match. Since `"Inflammation"` ≠ `"inflammation"`, the check failed.

## Fix Applied
Changed validation to normalize input before checking:
```python
if _norm(first) in NAME_STOP or _norm(last) in NAME_STOP: return False
```
Where `_norm(tok)` = `re.sub(r'[^a-z]', '', tok.lower())`

## Impact
- Before fix: `clean_name("Inflammation", "Warrior")` → `True` (WRONG)
- After fix: `clean_name("Inflammation", "Warrior")` → `False` (correctly rejected)

## New NAME_STOP Entries
Added these 6 false-positive name tokens discovered during Sep 16 scraping:
```
'inflammation', 'warrior', 'patient', 'user', 'contact', 'filename'
```

## Validation Evidence
- Ad-hoc verification script revealed 8 test failures before fix
- After fix: all 10 validator tests pass (5 valid leads + 5 garbage rejected)
- DB insert verification: 2 leads successfully inserted, duplicate detection works

## Files Modified
- `scripts/health_scout_insert_sep16.py` - NAME_STOP normalization fix
- `scripts/health_scout_fresh_sep16.py` - NAME_STOP normalization fix
- `references/health-scout-case-sensitivity-bug-fix.md` - this documentation

## Recommendations
1. All health-scout scripts should use normalized NAME_STOP checks
2. Regular ad-hoc verification testing should be incorporated into CI
3. New false-positive tokens should be added to NAME_STOP as discovered

## Reference
See `references/health-scout-session-sep16-case-bug.md` for full bug details and test evidence.