# Gate Diagnostic Sequence — When SQL Filter Confirmed Correct but 0/0 Persists

**Trigger**: Cycle returns 0/0, `SQL_FREE_EMAIL_FILTER` confirmed populated, infrastructure healthy — but no prospects pass validation. This sequence integrates three interdependent failure classes that compound.

**Cycle #1177 Sep 19 19:45 confirmed this pattern**: 515 candidates, SQL filter populated, `.gov` exception deployed, 100% rejected.

## Step 1: Gate-by-Gate Kill Analysis

Run the cycle script with gate logging. Count candidates passing EACH gate:

```
Gate 0: SQL FREE_EMAIL_FILTER (database-level)
Gate 1: is_bad_email() — Python email validation
Gate 2: is_placeholder_name() — Python name validation  
Gate 3: name_email_match() — Python name/email matching
Gate 4: Source-specific filters (six_state, npi_atlanta, etc.)
Gate 5: Dedup (name + email)
```

**If Gate 1 kills >80%** → rejection criteria too aggressive. Skip to Step 2.
**If Gate 1 passes but Gate 3 kills >80%** → name/email matching is the bottleneck. Check source data quality.

## Step 2: Check `.gov` Exception Ordering

In `is_bad_email()`, verify the `.gov` name-fragment check runs BEFORE `local.isdigit()`:

```python
# WRONG — isdigit runs first, kills all numeric .gov emails
if len(local) < 2 or local.isdigit(): return True  # kills 2546@elpasotexas.gov
if re.search(r'@.*\.gov$', email, re.I): ...       # never reached for numeric locals

# CORRECT — .gov check first, then isdigit
if re.search(r'@.*\.gov$', email, re.I):
    if first and has_name_fragment(first, local): return False
    if last and has_name_fragment(last, local): return False
if len(local) < 2 or local.isdigit(): return True  # only catches non-name .gov
```

**Test**: `is_bad_email("2546", first="Xavier", last="Ortiz", email="2546@elpasotexas.gov")`
- If name fragment matches → should return False (allow)
- If no match → True (reject — genuinely non-personal)

**Fix options**: (A) Reorder: move `.gov` check before isdigit. (B) Modify isdigit to allow name-matched numeric locals. See references/gov-exception-ordering-pitfall.md.

## Step 3: Check JUNK_DOMAINS Government Over-Rejection

Some script copies have valid government domains in JUNK_DOMAINS that the SQL filter correctly lets pass:
- `co.lynn.tx.us`, `psja.k12.tx.us`, `suffolk.lib.ny.us`, `co.liberty.tx.us` — real employee email domains, NOT free email providers
- They survive SQL filter (not .com), get killed by JUNK_DOMAINS in Python

**Check**: `grep -A100 "JUNK_DOMAINS = {" cycleNNNN_find_apply.py | grep "\.us\|\.org\|\.mil\|\.edu"` — validate each entry against actual email patterns. Remove valid government/institutional domains. Rely on `.gov`/`.us` name-fragment exception instead.

See references/cycle1177-junk-domain-gov-over-rejection.md.

## Step 4: Check Python FREE_EMAIL_RE Version Drift

Compare `FREE_EMAIL_RE` across all script copies:

```bash
for f in /home/agents/workspace/cycleNNNN_find_apply.py \
         /home/agents/workspace/scripts/cycleNNNN_find_apply.py \
         /home/successbrian/gotbackup-agent-output/cycleNNNN_find_apply.py; do
    echo "=== $f ==="
    grep -A20 "FREE_EMAIL_RE = re.compile" "$f"
done
```

If domains differ (e.g., workspace missing `ymail`, `cox`, `rcn`), records with those domains pass workspace but fail gotbackup. **The cron version is what executes** — its FREE_EMAIL_RE must cover all free email domains.

## Step 5: Check JUNK_DOMAINS Count Divergence

Count entries in each version. If counts differ by 5+, the cron version (usually workspace root) is the bottleneck. Sync the MOST COMPREHENSIVE list to all copies.

## Step 6: Per-Source Pass Rate

After gates pass but still 0/0, calculate per-source pass rate. If >50% of sources have <5% pass rate AFTER gates are fixed, the problem is SOURCE DATA, not gates. Fixing gates further won't help. Check source freeze.

## Decision Tree

```
0/0 cycle
├── SQL filter empty? → Restore filter (Sep 16 pattern)
├── SQL filter populated ✓
│   ├── Gate 1 (is_bad_email) kills >80%?
│   │   ├── .gov ordering broken? → Fix ordering (Step 2)
│   │   ├── JUNK_DOMAINS over-rejection? → Clean JUNK_DOMAINS (Step 3)
│   │   └── FREE_EMAIL_RE drift? → Sync all copies (Step 4)
│   ├── Gate 1 passes, Gate 3 kills >80%?
│   │   → Source data quality collapse — audit sources (Step 6)
│   └── All gates pass but 0/0?
│       → Source freeze or ORDER BY contamination
└── Multi-day 0/0 across all sources?
    → Check source freeze. Re-import required.
```

## Verified Actions (Cycle #1177 Sep 19)

1. `.gov` name-fragment exception DEPLOYED across all 6 script copies — but INEFFECTIVE due to isdigit() ordering
2. JUNK_DOMAINS government domains (`co.lynn.tx.us`, etc.) confirmed in workspace/scripts copy
3. Source freeze confirmed: 0 records created Sep 16-19+ across ALL 11 sources
4. Even with maximally relaxed filters, <1 viable lead possible from frozen data
5. **Resolution**: Source re-import required. No filter/gate adjustment can recover leads from frozen data.