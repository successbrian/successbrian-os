# Fresso Typo — Aug 29, 2026 (Verified Bug)

## The Bug

In the cross-city scout status verification logic, a typo in the legitimate host list caused a **false hijack flag** on `oliabo-fresno`.

### Broken Code (causes false positive)

```python
# Typo: "oliabo-fresso" (missing 'n' in "fresno")
is_legit_host = (
    (scout_name == "oliabo-atlanta" and s_host.lower() == "k11-alpha") or
    (scout_name in ["oliabo-fresso", "oliabo-nashville", "oliabo-chicago"]
     and s_host.lower() == "alpha")
)
```

**Result:** `oliabo-fresno` (correct spelling) fails the `in` check → `legit_host: false` → `hijack_flag: true` (false alarm)

### Fixed Code

```python
# Correct: "oliabo-fresno" (with 'n')
is_legit_host = (
    (scout_name == "oliabo-atlanta" and s_host.lower() == "k11-alpha") or
    (scout_name in ["oliabo-fresno", "oliabo-nashville", "oliabo-chicago"]
     and s_host.lower() == "alpha")
)
```

## Impact

- **Before fix:** `oliabo-fresno` incorrectly flagged as `hijack_flag: true`
- **After fix:** `oliabo-fresno` correctly shows `legit_host: true, hijack_flag: false`

## Detection

The bug was caught because:
1. `oliabo-fresno` is known to run on `host=alpha` (legitimate)
2. The script showed `legit_host: false, hijack_flag: true` despite correct host/role
3. Visual inspection revealed the missing 'n' in the list literal

## Lesson

**Always copy-paste agent IDs from a verified source** rather than hand-typing in list literals. The agent IDs are:
- `oliabo-fresno`
- `oliabo-nashville`
- `oliabo-chicago`
- `oliabo-atlanta`

Single-character typos in list membership checks produce silent logic errors that only surface in downstream boolean flags.