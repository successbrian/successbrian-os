# Paperclip System Research (Jul 28-29, 2026)

## What Is Paperclip

Paperclip (github.com/paperclipai/paperclip) is an open-source agent orchestration system. 44K+ GitHub stars. Node.js server + React UI. Organizes AI agents into company structures with CEO, CTO, Engineer, QA roles. "If OpenClaw is an employee, Paperclip is the company."

We cloned the repo and studied its architecture to compare against SBOS.

## Key Patterns We Adapted

### 1. CheckResult Pattern
Paperclip's check system returns `{name, status: pass|warn|fail, message, canRepair, repair(), repairHint}`. We built `sbos_checks.py` with the same pattern — 4 checks (SearXNG throughput, goal coverage, completion loops, improvement ledger) with auto-repair capability.

### 2. QA/Verification Role
Paperclip has a dedicated QA agent separate from Engineer. The QA never builds — only verifies. We adapted this as `verify_result()` in crewai_worker.py — rejects generic completions, requires WHAT WAS DONE + WHAT CHANGED + VERIFICATION.

### 3. CEO Agent with Delegation Mandate
Paperclip's CEO instructions: "You MUST delegate work rather than doing it yourself. Never write code, implement features, or fix bugs yourself." We adapted this as the CEO Heartbeat (ceo_heartbeat.py) — strategic review every 4h.

### 4. Board Approval Gate
Paperclip requires board claim before spawning agents or major changes. We created goals for this pattern but haven't implemented the gate yet.

### 5. Budget Tracking
Paperclip tracks cost per agent with budget policies, thresholds, and incidents. We have free DeepSeek credits so this is lower priority, but the pattern is documented.

### 6. Team Templates
Paperclip has 16 pre-built company templates (product engineering, content machine, core exec team). Each with TEAM.md, agents/AGENTS.md per role, projects/PROJECT.md, tasks/TASK.md.

## What Paperclip DOESN'T Have (Our Innovation)

1. **Improvement Velocity Score** — Paperclip tracks recovery actions but has no numeric 0-100 score for ecosystem improvement. We built this.
2. **Metric Delta Tracking** — Paperclip doesn't extract before→after values from task completions. Our improvement scanner does.
3. **Pipeline-Specific Monitoring** — Paperclip is generic. Our Pipeline Pulse monitors SearXNG, holehe, enrichment, and counter freshness specifically.
4. **Intel Inbox / Serendipity Capture** — Paperclip has no equivalent of capturing rejected/filtered data for pattern detection.
5. **Quality Gate + Intel Capture Wiring** — Our quality gate doesn't just filter — rejected data flows to intel inbox. Paperclip has no equivalent.

## Key Gaps (Both Systems)

- **Goal-Level Resilience:** Neither system has "this approach failed, try a completely different one." Both retry at the task level but don't replan at the goal level.
- **Self-Improvement Velocity:** Paperclip has a "Reflect" agent that proposes improvements. We have numeric tracking. Neither has fully automated improvement loops.

## Paperclip Codebase Structure

- `server/src/services/` — heartbeat, budgets, recovery-observability, issues, projects
- `cli/src/checks/` — CheckResult pattern with auto-repair
- `cli/src/commands/` — CLI commands
- `packages/teams-catalog/` — 16 team templates in catalog/bundled/ and catalog/optional/
- `packages/skills-catalog/` — Agent skill templates
- `server/src/board-claim.ts` — Board approval challenge system

## Cloned At

`/tmp/paperclip/` — cloned with `git clone --depth 1 https://github.com/paperclipai/paperclip.git` on Jul 29, 2026.
