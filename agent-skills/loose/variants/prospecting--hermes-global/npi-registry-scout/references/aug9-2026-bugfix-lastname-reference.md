# NPI Fresno Discovery v2 — Bugfix (Aug 9, 2026)

## Symptom
Running `scripts/npi-fresno-discovery-v2.py` in cron mode raised a `NameError` during NPI result processing. The script crashed before inserting any leads.

## Root Cause
Line 142 referenced an undefined variable `last_name` instead of the local `last_raw`:

```python
# BROKEN
if not first_raw or not last_name:
    continue
```

`last_name` does not exist in that scope; the variable from the NPI response is `last_raw`.

## Fix
```python
# CORRECT
if not first_raw or not last_raw:
    continue
```

## Verification
After applying the fix, the script completed successfully:
- 8,836 providers checked
- 8,130 new leads inserted into `people_unified.people`
- 8,125 phone records inserted
- Pipeline `oliabo_nashville` linked with status `suspect`
- A2A hub report HTTP 200 confirmed

## Recommended Action
Patch `scripts/npi-fresno-discovery-v2.py` line 142 to use `last_raw`. This is a one-character fix (`last_name` → `last_raw`) that unblocks the entire Fresno metro NPI discovery cycle.

## Workaround Used (Aug 9, 2026)
Created a corrected execution copy at `/tmp/npi_fresno_cycle.py` and ran it directly via `terminal("python3 /tmp/npi_fresno_cycle.py")`. This bypassed the broken skill script without waiting for a skill patch.
