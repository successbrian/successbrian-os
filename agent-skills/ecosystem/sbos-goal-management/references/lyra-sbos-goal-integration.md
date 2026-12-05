# Lyra SBOS Automation — Goal Management Integration
**Created:** September 14, 2026
**Purpose:** Document how Lyra's automation layer integrates with SBOS goal management

## Overview
Lyra's self-improving automation layer now feeds directly into SBOS goal management by:
1. Creating kanban tasks for recurring issues (via `kanban_operate`)
2. Proposing fix-registry entries that become executable automation
3. Escalating critical issues to Brian/Meghan via knowledge bridge
4. Logging all automation activity for audit trail

## Integration Points

### 1. Kanban Task Creation → SBOS Goals
When the automation loop detects patterns needing human attention, it creates kanban tasks that map to SBOS goals:

```python
# In automation_loop.py
for pattern in patterns:
    if pattern["count"] >= 5 and not pattern["pattern"].startswith("service_down:"):
        kanban_operate(action="create",
            title=f"Investigate recurring: {pattern['pattern']} ({pattern['count']}x in 24h)",
            assignee="altair",
            priority="high",
            description=f"Pattern: {pattern['pattern']}\nCount: {pattern['count']}\nLast seen: {pattern['last_seen']}\n\nAdd to fix-registry or adjust thresholds.")
```

These tasks appear in the SBOS kanban board and can be linked to goals via the `goal_id` field.

### 2. Fix Registry → Auto-Executable Tasks
Proposed fixes are inserted into the `fix_registry` table. The `sbos-autonomous-executor` daemon (Goal 1668, Initiative 27) reads this table and executes fixes automatically.

```python
# Fix registry entry created by automation_loop.py
{
    "id": "auto_high_load_v2",
    "name": "Auto High Load Mitigation v2",
    "condition": "load_1min > 25",
    "command": "systemctl restart holehe-turbo && systemctl restart msv-enrich && sleep 5 && pkill -f 'ollama serve' 2>/dev/null; true",
    "description": "Kill heavy ollama processes, restart enrichment workers",
    "auto": True,
    "status": "active"
}
```

### 3. Alert Escalation → Knowledge Bridge + Dreams
Critical failures escalate via `alert_escalate.py`:
- Writes to `altair.agent_dreams` (dream_type='alert')
- Writes to `altair.knowledge_bridge` (target='all')
- For critical: writes to `altair.question_engine` for Brian

This ensures the fleet is aware of infrastructure issues.

### 4. Health Check Data → Progress Rollup
The 15-min health checks generate structured data that feeds the nightly progress rollup (`sbos_progress_rollup.py`):
- Service uptime metrics
- Auto-fix success rates
- Issue frequency trends

## Goal Mapping

| Lyra Automation Output | SBOS Goal/Task |
|------------------------|----------------|
| Kanban tasks for patterns | Tasks under "Ecosystem Hygiene" (Initiative 27) |
| Fix registry proposals | Tasks under "sbos-autonomous-executor" (Goal 1668) |
| Threshold recommendations | Tasks under "Ecosystem Hygiene" config management |
| Critical alerts | Tasks under "Alert Resolution" (Goal 1671) |

## Daily Automation Loop as SBOS Task

The automation loop itself is an SBOS task:
- Goal: "Ecosystem Hygiene & Autonomous Operations" (Initiative 27)
- Task: "Run daily automation loop at 7:00 AM" (created via `sbos-automation-loop.timer`)
- Output: Kanban tasks, fix proposals, threshold recommendations

## Verification

The system is verified via:
1. **Ad-hoc checks**: 34/34 PASSED (modules, services, SOUL.md, deploy script)
2. **Syntax checks**: All 10 Python modules pass `py_compile`
3. **Import tests**: All modules import with mocked `sbos_db`
4. **Systemd verify**: All 5 service/timer files pass `systemd-analyze verify`

## Deployment

```bash
# Deploy Lyra's automation layer
sudo bash /home/successbrian/deploy_lyra_sbos.sh

# Verify
systemctl status hermes-lyra-gateway.service
systemctl status lyra-15min-health.timer
systemctl status lyra-automation-loop.timer

# Test manual run
cd /home/successbrian/.hermes/profiles/lyra/scripts/sbos
/home/successbrian/.hermes/hermes-agent/venv/bin/python lyra_15min_health.py --once
/home/successbrian/.hermes/hermes-agent/venv/bin/python automation_loop.py
```

## Self-Improving Property

Each day the automation loop runs:
1. New patterns detected from 96 health checks
2. New fix proposals added to fix_registry
3. Executor runs fixes automatically next time pattern occurs
4. Fewer manual interventions needed over time
5. System automates more each day

This directly supports Brian's goal: "Lyra needs to help us automate the system more and more each day."