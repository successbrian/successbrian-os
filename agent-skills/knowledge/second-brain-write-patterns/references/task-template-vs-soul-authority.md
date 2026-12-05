# Task Template vs SOUL.md Authority

**When**: A cron task or Brian message provides code snippets with hardcoded values (Redis keys, DB names, table locations, ports) AND SOUL.md documents different values.

**Rule**: SOUL.md wins. Task templates are generated from potentially stale context. SOUL.md contains verified, session-hardened knowledge.

**Example (Sep 18 2026)**:
- Task template said: `r.lpush("successbrian:outbox", ...)`
- SOUL.md documented: Redis outbox key is `altair:outbox` (NOT `successbrian:outbox`)
- Resolution: Used `altair:outbox` per SOUL.md. Stale key would have silently succeeded (Redis auto-creates lists on LPUSH).

**Why this matters**: Wrong Redis keys, DB names, or ports can silently succeed. The wrong action looks like the right action unless you explicitly verify.

**Checklist before executing task code**:
1. Compare every hardcoded key/DB/table/port in the task template against SOUL.md
2. Check SOUL.md sections: "Script version drift", "When I Don't Know — HARD-CODED Lookup", "Continuity — Session STARTUP"
3. If any conflict found, use SOUL.md value and flag the discrepancy
