# Autonomous Huddle Verification Pattern

**Created:** Aug 9, 2026
**Context:** First autonomous cross-VP huddle run verification — all 7 database checks passed

## Overview

After deploying autonomous cross-VP huddles, a systematic verification pattern ensures the executor works correctly end-to-end. This pattern is reusable for any autonomous system that writes to SBOS and schedules recurring work.

## Verification Dimensions

### 1. Execution Verification
```python
# Run executor, check exit code
result = subprocess.run([python, script], capture_output=True, timeout=180)
assert result.returncode in (0, 1)  # 0=healthy, 1=warnings
```

### 2. Database State Verification (7 Core Checks)

| Check | Query | Expected |
|-------|-------|----------|
| Autonomous sessions created | `SELECT COUNT(*) FROM huddle_sessions WHERE initiated_by='autonomous'` | ≥ scheduled count |
| Goals created (source='autonomous_huddle') | `SELECT COUNT(*) FROM goals WHERE source='autonomous_huddle'` | 1 per session |
| Projects created (2 per goal) | `JOIN goals→projects WHERE source='autonomous_huddle'` | 2 × goals |
| Tasks created (1 per project) | `JOIN goals→projects→tasks WHERE source='autonomous_huddle'` | 1 per project |
| Altair notified | `SELECT COUNT(*) FROM knowledge_bridge WHERE sender='huddle-system' AND target='altair' AND subject='Autonomous Huddle Complete'` | ≥ sessions |
| Schedules updated (last_run_at) | `SELECT COUNT(*) FROM autonomous_huddle_schedule WHERE last_run_at IS NOT NULL` | ≥ enabled count |
| Next runs scheduled | `SELECT COUNT(*) FROM autonomous_huddle_schedule WHERE next_run_at > NOW()` | = enabled count |

### 3. Cross-Contamination Check
- Verify no other mode headers appear in output
- Verify correct mode header appears exactly once

### 4. Backward Compatibility
- `.md` file exists for human reading
- Expected sections present (Executive Summary, Key Metrics, Agenda, Decisions)

## Automated Verification Script Template

```python
#!/usr/bin/env python3
"""Ad-hoc verification for autonomous system X"""

import subprocess, psycopg2

DB = "dbname=ecosystem_central user=successbrian host=localhost"

def run_system(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180)

def verify_db():
    conn = psycopg2.connect(DB)
    cur = conn.cursor()
    checks = {}
    
    # Add verification queries here
    cur.execute("SELECT COUNT(*) FROM ...")
    checks["name"] = cur.fetchone()[0] >= expected
    
    conn.close()
    return checks

def main():
    # 1. Run system
    ec, out, err = run_system([...])
    assert ec in (0, 1)
    
    # 2. Verify DB
    checks = verify_db()
    all_ok = all(checks.values())
    
    # 3. Report
    for name, passed in checks.items():
        print(f"{'✅' if passed else '❌'} {name}: {passed}")
    
    return 0 if all_ok else 1
```

## Key Principles

1. **Never trust logs alone** — Always verify database state
2. **Test idempotency** — Run twice, second run should be no-op or correctly scheduled
3. **Check cross-contamination** — Mode-specific outputs don't leak
4. **Verify scheduling** — `next_run_at` correctly computed
5. **Flag review** — Autonomous ≠ unsupervised; review gate required

## Files
- Verification script template: `/tmp/hermes-verify-<system>.py` (ephemeral)
- Permanent pattern: this reference
- Example run: Aug 9, 2026 — 7/7 checks passed for autonomous huddle executor

## Related Patterns
- `master-health-check-pattern.md` — Mode-aware health check verification
- `cross-vp-huddle-system.md` — Huddle system architecture
- `autonomous-huddle-executor.md` — Executor implementation details