# `.gov` Name-Fragment Exception Ordering Pitfall

**Discovered**: Cycle #1177, Sep 19 2026
**Status**: CONFIRMED BROKEN — fix deployed but inert for numeric local parts

## The Problem

The `.gov` name-fragment exception in `is_bad_email()` (lines 264-270 of cycleNNN_find_apply.py) **exists but CANNOT FIRE** for employee-ID-style government emails because `local.isdigit()` at lines 237-238 runs first and short-circuits ALL numeric local parts.

Every `.gov` record returned by cycle scripts has a numeric local part (employee ID):
```
2546@elpasotexas.gov   → local="2546"  → isdigit()=True → REJECTED at line 237
1864@elpasotexas.gov   → local="1864"  → isdigit()=True → REJECTED at line 237
2185@elpasotexas.gov   → local="2185"  → isdigit()=True → REJECTED at line 237
```

**Result**: Cycle #1177 Sep 19 19:45 ran 0/515 with the `.gov` exception deployed but functionally inert.

## Fix Options

### Option A: Reorder checks (recommended)
Move `.gov` name-fragment check BEFORE `local.isdigit()` in `is_bad_email()`:
```python
# BEFORE the isdigit reject:
if re.search(r'@.*\.gov$', email, re.I):
    if first and has_name_fragment(first, local):
        return False
    if last and has_name_fragment(last, local):
        return False
# THEN the isdigit reject:
if len(local) < 2 or local.isdigit():
    return True
```

### Option B: Modify isdigit check
```python
if len(local) < 2 or (local.isdigit() and not (
    re.search(r'@.*\.gov$', email, re.I) and
    (first and has_name_fragment(first, local) or
     last and has_name_fragment(last, local))
)):
    return True
```

## Verification

After patching, test:
```python
is_bad_email("2546", first="Xavier", last="Ortiz", email="2546@elpasotexas.gov")
```
If no name fragment matches (likely for numeric IDs), the record is genuinely non-personal — source data is the bottleneck, not the gate.

## Related
- `.gov` Name-Fragment Exception section in parent skill (deployed Sep 19 across 6 script copies)
- Source freeze diagnostic: `references/cycle1177-source-freeze-diagnostic.md`
- JUNK_DOMAINS government over-rejection: `references/cycle1177-junk-domain-gov-over-rejection.md`
