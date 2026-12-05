# Autonomous Huddle System — Status & Findings (Aug 23, 2026)

## Executive Summary
The autonomous cross-VP huddle system (enrichment-specialist ↔ 8 domain VPs, every 6 hours) **stopped executing after Aug 13**. Weekly strategic huddles (meghan-alpha ↔ altair/dealsdesk) **never executed**. The Aug 22 daily huddles (altair ↔ lyra) produced **0 agreements/tasks** due to TUI output parsing failure.

---

## 1. Autonomous Enrichment Huddles — DEAD since Aug 13

### Schedule (from `autonomous_huddle_schedule`)
| ID | Left Agent | Right Agent | Cron | Last Run | Next Run |
|----|------------|-------------|------|----------|----------|
| 1 | enrichment-specialist | oliabo-lead | 0 9 * * 1,2,4,5 | 2026-08-13 18:15 | 2026-08-14 00:15 |
| 2 | enrichment-specialist | gotbackup | 0 9 * * 1,2,4,5 | 2026-08-13 18:16 | 2026-08-14 00:16 |
| 3 | enrichment-specialist | onetrade | 0 9 * * 1,2,4,5 | 2026-08-13 18:15 | 2026-08-14 00:15 |
| 4 | enrichment-specialist | lynked-up | 0 9 * * 1,2,4,5 | 2026-08-13 18:16 | 2026-08-14 00:16 |
| 5 | enrichment-specialist | dealsdesk | 0 9 * * 1,2,4,5 | 2026-08-13 18:16 | 2026-08-14 00:16 |
| 6 | enrichment-specialist | real-estate-lead | 0 9 * * 1,2,4,5 | 2026-08-13 18:16 | 2026-08-14 00:16 |

### Execution History
- **Aug 10:** 18 huddles (9:00, 15:15, 21:30)
- **Aug 11:** 24 huddles (03:45, 10:00, 16:15, 22:30)
- **Aug 12:** 0 huddles
- **Aug 13:** 12 huddles (12:00, 18:15) — **LAST RUNS**
- **Aug 14-22:** **0 huddles**

### Root Cause Hypotheses (ranked)
1. **Cron not firing** — `autonomous_huddle_executor.py` cron job disabled/failed
2. **`enrichment-specialist` profile missing** — no local `~/.hermes/profiles/enrichment-specialist/`
3. **Schedule disabled in DB** — but `enabled = t` for all 8 rows
4. **Process crash + no restart** — executor died and wasn't supervised

### Verification Commands
```bash
# Check if executor cron exists and is running
crontab -l | grep autonomous_huddle_executor
ps aux | grep autonomous_huddle_executor

# Check enrichment-specialist profile
ls -la ~/.hermes/profiles/enrichment-specialist/

# Check cronjob list (Hermes)
hermes cron list | grep -i huddle

# Manual test run
python3 /home/successbrian/scripts/autonomous_huddle_executor.py --once
```

---

## 2. Weekly Strategic Huddles — NEVER EXECUTED

### Schedules
| ID | Left | Right | Cron | Last Run |
|----|------|-------|------|----------|
| 9 | meghan-alpha | altair | 0 8 * * 1 (Mon 8am) | NULL |
| 10 | meghan-alpha | dealsdesk | 0 9 * * 3 (Wed 9am) | NULL |

### Root Cause (Documented in pitfall #13, `huddle-management-system` SKILL.md)
- `meghan-alpha` is a **Gamma-node agent** — no local profile on K11-Alpha
- `daily_cycle.py` skips any VP without `~/.hermes/profiles/<vp>/`
- Result: `minimum_cadence` shows `0/2` for meghan-alpha every day, but cycle skips her

### Fix Options
1. **Bridge-routed huddle path** — execute via A2A hub instead of local `hermes chat`
2. **Exclude Gamma-node agents from `vp_huddle_minimums`** — stop false-firing agenda items
3. **Add local stub profile** — minimal profile that routes to Gamma via bridge

---

## 3. Aug 22 Daily Huddles (altair ↔ lyra) — False Positives, 0 Output

### Sessions
| Session ID | Time | Focus | Rounds | Agreements | Tasks |
|------------|------|-------|--------|------------|-------|
| 76f488d6... | 04:15 | Unmanaged gateway processes | 3 | 0 | 0 |
| 08e5bca6... | 00:11 | Unmanaged gateway processes | 3 | 0 | 0 |

### Issues
1. **Scanner false positive (pitfall #14)** — Pre-fix scanner flagged legitimate user-level systemd units as "unmanaged". Fix deployed Aug 22 (collect user-level MainPIDs via `systemctl --user`). These huddles may have run with pre-fix logic.
2. **Zero decisions extracted (pitfall #12)** — `hermes chat -q` emits TUI-wrapped output; `parse_decisions_and_tasks` uses `line.startswith("DECISION:")` which never matches box-drawing/indented lines. **Every huddle yields 0 agreements, 0 tasks, 0 follow-ups.**

### Verification
```bash
# Check if scanner fix is live
python3 -c "
from huddle_management import HuddleManager
m = HuddleManager()
potentials = m.scan_for_upgrade_potentials()
for p in potentials:
    print(p['title'], p['description'])
"

# Check agreements since Aug 22
psql -c "SELECT * FROM huddle_agreements WHERE decided_at >= '2026-08-22';"
```

---

## 4. No "Powwow" Table — Terminology Clarification

**No table named `*powwow*` exists** in `ecosystem_central`. The ecosystem uses:
- **Huddles** (`huddle_sessions`, `huddle_agreements`, `huddle_messages`) — structured VP deliberations
- **Autonomous huddles** (`autonomous_huddle_schedule`, `autonomous_huddle_executor.py`) — scheduled cross-VP
- **Group powwows** — referenced in `ecosystem-orchestration` as `auto_huddle.py` multi-VP sessions (weekly-council, night-strategic, etc.) but not a separate table

---

## 5. Recommended Immediate Actions

### Priority 1 (Today)
- [ ] Audit `enrichment-specialist` profile existence and cron status
- [ ] Check `autonomous_huddle_executor.py` cron — is it running?
- [ ] Run manual executor test: `python3 /home/successbrian/scripts/autonomous_huddle_executor.py --once`

### Priority 2 (This Week)
- [ ] Fix meghan-alpha cadence (bridge route OR exclude from minimums)
- [ ] Deploy pitfall #12 fix: switch `run_agent_turn` to structured output or direct API
- [ ] Verify scanner fix deployed — re-run scan manually, confirm 0 results

### Priority 3 (Before Next Saturday Deep-Dive)
- [ ] Consolidate duplicate skills: `huddle-management-system` + `systems/huddle-system` + `huddle-deliberation` + `huddle-deliberation-system` + `huddle-system` (5 skills for same domain)
- [ ] Add `huddle_followups` persistence verification to executor
- [ ] Document bridge-routed huddle pattern for Gamma-node agents

---

## Related References (in ecosystem-orchestration)
- `references/autonomous-huddle-executor.md`
- `references/autonomous-huddle-scheduler.md`
- `references/cross-vp-huddle-system.md`
- `references/master-health-check-pattern.md`
- `references/huddle-management-system.md` (if exists)