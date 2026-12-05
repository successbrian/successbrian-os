# JUNK_DOMAINS Government Over-Rejection (Cycle #1177 Sep 19)

## Problem
The workspace/scripts copy of `cycle1177_find_apply.py` has valid government
email domains explicitly blocklisted in JUNK_DOMAINS:

```python
JUNK_DOMAINS = {
    ...
    'co.lynn.tx.us',    # Lynn County TX government
    'psja.k12.tx.us',   # PSJA ISD school district
    'suffolk.lib.ny.us', # Suffolk County library
    'co.liberty.tx.us',  # Liberty County TX government
    ...
}
```

These are institutional/government employee emails — NOT free email
providers. The SQL `SQL_FREE_EMAIL_FILTER` (which only excludes `\.com$`)
correctly lets them pass. But the Python `is_bad_email()` function catches
them via JUNK_DOMAINS BEFORE the `.gov` name-fragment exception can
evaluate them.

## Impact
When the `.gov` name-fragment exception (deployed Sep 19 across all 6
script copies) unblocks `.gov` domains, these `.us` subdomains remain
blanket-rejected. Valid government employees (nurses at county hospitals,
inspectors at city offices, school district staff) are thrown out.

## Evidence — Cycle #1177 Sep 19
- `xavier.ortiz@co.lynn.tx.us` (Joseph Ortiz) — rejected, name DOES match
  (last name "Ortiz" appears in local part). Blocked by JUNK_DOMAINS entry
  for `co.lynn.tx.us` in workspace/scripts version.
- The workspace root version (311 JUNK_DOMAINS) does NOT include
  `co.lynn.tx.us`, so the workspace version running in cron allows it through.
- The workspace/scripts version (318 JUNK_DOMAINS) DOES include it.

## Scope of False Rejections
Deep analysis found 10 records in cslb_contractors and 8 in npi_atlanta
that pass SQL filter, have institutional domains (.us/.org/.mil), but lack
name-fragment matches in their email local part. These are legitimately
rejected (low-quality), but the number is small relative to the source pool.

## Fix Priority
1. Remove valid government subdomains from JUNK_DOMAINS in ALL script copies
2. Rely on the `.gov`/`.us` name-fragment exception instead
3. Sync JUNK_DOMAINS counts across workspace (311), workspace/scripts (318),
   and gotbackup-agent-output (280) — currently a 38-domain gap
4. Only block government domains that are PROVEN contamination sources
   (e.g. generic role accounts like `info@co.lynn.tx.us`)

## Verification
Before deploying JUNK_DOMAINS changes, run:
```bash
grep -A100 "JUNK_DOMAINS = {" cycleNNN_find_apply.py | grep -E "\.us$|\.org$|\.mil$|\.edu$"
```
Validate each entry against actual source data patterns.
