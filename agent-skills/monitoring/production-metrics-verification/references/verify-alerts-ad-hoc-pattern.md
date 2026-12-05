# verify_alerts.py — Read-Only Alert State Inspection

## Problem this solves

`production_reactions.py` is the reaction engine's main runner. When run live (non-dry-run), it:
- Executes fix functions (`restart_msv_lookup`, `restart_vera_worker`, etc.)
- Marks alerts as `acknowledged = true`
- May send HUP/SIGTERM signals to worker processes
- Inserts into `successbrian_outbox` for escalations

These side effects **mutate alert state**. After a live run, `get_active_alerts()` may return zero rows because all alerts were acknowledged — even if the underlying problems are unresolved. This makes it impossible to do a "before/after" comparison or verify cooldown state without losing the original alert snapshot.

## Solution

`verify_alerts.py` is a **read-only** alternative that:
- Queries `production_alerts` for `acknowledged = false AND resolved = false` alerts
- Prints current value, target, and trigger timestamp for each known metric
- Checks `successbrian_outbox` for recent `PRODUCTION ALERT` escalations (6h window)
- Does NOT modify any table, send signals, or restart processes

## Usage

```bash
python3 scripts/verify_alerts.py
```

## Output contract

```
=== ALERT METRICS VERIFICATION ===
<pipeline>.<metric>: current=<value>, target=<value>, triggered=<timestamp>
...
=== ESCALATION COOLDOWN CHECK (last 6h) ===
escalation: <message_text>... at <timestamp>
```

## When to use

- **Before running `production_reactions.py` live**: capture current alert state as a baseline
- **After running `production_reactions.py` live**: verify which alerts remain and check cooldown state without re-acknowledging them
- **During debugging**: inspect cooldown state without triggering side effects
- **In cron jobs**: when you need to know "are there active alerts?" without modifying state

## Ad-hoc verification pattern (Sep 7 2026)

When validating a new verification script or checking script behavior:

1. Write a temporary Python script that imports/executes the target script
2. Use `ast.parse()` for syntax validation
3. Run the script live against the real DB
4. Assert expected output sections and data patterns are present
5. Delete the temp script after verification

Example pattern used Sep 7 2026:

```python
# temp script: hermes-verify-*.py
import ast, sqlite3, subprocess, sys, os, tempfile

SCRIPT_PATH = '/home/successbrian/.hermes/scripts/verify_alerts.py'

# 1) Syntax gate
with open(SCRIPT_PATH) as f:
    src = f.read()
ast.parse(src)

# 2) Output contract assertions
required = [
    '=== ALERT METRICS VERIFICATION ===',
    '=== ESCALATION COOLDOWN CHECK (last 6h) ===',
]
for s in required:
    assert s in src

# 3) Live execution + behavioral assertions
p = subprocess.run([sys.executable, SCRIPT_PATH], capture_output=True, text=True, timeout=60)
assert p.returncode == 0
assert 'NO ACTIVE ALERT' in p.stdout
assert 'escalation:' in p.stdout
print('VERIFICATION_PASSED')
```

**Key insight**: Running `production_reactions.py` live clears active alerts from `production_alerts` (marks them acknowledged). A subsequent `verify_alerts.py` run will show `NO ACTIVE ALERT` for those metrics — not because the problems are resolved, but because the reaction engine acknowledged them. Always run the read-only verifier BEFORE the live reaction engine if you need an accurate pre-fix snapshot.

## Cron-safe verification

When the Python toolchain is unavailable in the cron environment, verify cooldown state directly via psql:

```sql
-- Check active unacknowledged alerts
SELECT pipeline_name, metric_name, current_value, threshold_value, triggered_at
FROM production_alerts
WHERE resolved = false AND acknowledged = false
ORDER BY triggered_at DESC;

-- Check recent escalations (mimics should_escalate_to_brian)
SELECT agent, message_text, created_at
FROM successbrian_outbox
WHERE agent = 'altair'
  AND message_text LIKE '%PRODUCTION ALERT%'
  AND created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC;
```

## References

- `references/2026-09-07-cron-silent-validation.md` — Full session report: dry-run empty but DB held acknowledged-but-unresolved alerts under cooldown; all correctly suppressed by dedup gate
- `production-reaction-engine` skill — Reaction engine workflow, cooldown semantics, DeepSeek hard-stop procedures
