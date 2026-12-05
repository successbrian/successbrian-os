# Joint Powwow with 100% Ownership Assignment
# Pattern established Aug 8, 2026 — MSV scraper crisis

## When to Use
When two (or more) VPs have overlapping domain interest in a crisis and need to produce a unified decision with clear accountability. Use after each VP has completed their own one-on-one huddle/audit — never as the first step.

## The Pattern

### Phase 1: Independent Audits (one-on-one huddles)
Each VP investigates from their domain perspective. Output: structured audit report.

**Lyra's lens:** Infrastructure. Process counts, PIDs, RAM, systemd state, uptime, database tables, cron/screen sources, root cause of undetected failure.
**Enrichment Specialist's lens:** Quality. Throughput metrics, task status distribution, success rates, comparison to alternatives, data-backed recommendations.

### Phase 2: Joint Powwow (single delegate_task)
Both VPs deliberate together in one subagent. Must produce:

1. **KILL LIST** — exact systemctl commands, no vague "consider removing"
2. **KEEP LIST** — what survives and WHY, with metrics
3. **OWNERSHIP** — ONE VP owns it 100%, or a clear split (e.g., "Lyra owns infrastructure, Enrichment Specialist feeds quality KPIs but does not own MSV")
4. **MONITORING** — production-based alerts with specific queries and thresholds. NOT "watch processes" — "query output"
5. **RECOVERY** — auto-restart policy, dead-browser detection, NULL-result alert thresholds, escalation timeline
6. **DISAGREEMENT** — the ONE thing they can't agree on (if any) escalated to Brian

### Phase 3: Execution
Execute the kill list immediately. Start the monitoring. The assigned owner is now accountable — no ambiguity.

## Critical Rules

- **Must be TWO separate audits first.** Joint powwow without individual audits produces shallow consensus.
- **Ownership must be 100%.** No "we'll both watch it." One VP is accountable. The other feeds input but doesn't own.
- **Kill list must be executable.** Systemctl commands, PIDs to kill, services to mask. Not "consider removing X."
- **Production-based monitoring only.** "Is it producing?" queries, not "is it running?" checks.

## MSV Case Study (Aug 8, 2026)

- Phase 1: Lyra audit (19 processes, 5 groups, root cause: 4-layer monitoring failure)
- Phase 1: Enrichment Specialist audit (MSV is #2 pipeline at 47K/24h, 4 scrapers are single points of failure)
- Phase 2: Joint powwow → Kill 13, keep 6. Lyra owns 100%. Monitoring: `people.tasks` completions every 15 min, zero for 1h = CRITICAL.
- Phase 3: Killed 15 (including 2 that respawned). Masked workers so they can't restart. 4 Chromium scrapers remain.
- Escalation: Dead-browser verified scrapers — Lyra says kill, Enrichment Specialist says investigate 24h. Brian decides.

## Prompt Template for Joint Powwow

```
JOINT POWWOW: {VP1} + {VP2}. Both completed audits. Deliberate together, produce ONE unified plan.

{VP1'S FINDINGS}: {summary}
{VP2'S FINDINGS}: {summary}

Deliberate in-character. {VP1 personality/voice}. {VP2 personality/voice}. Reach consensus.
Output: (1) Kill list with exact commands, (2) Keep list with justification, (3) 100% ownership assignment,
(4) Production-based monitoring with specific queries/thresholds, (5) Recovery/escalation plan,
(6) ONE disagreement for Brian to decide (if any).
```
