---
name: autonomous-worker-architecture
title: Autonomous Worker Architecture
description: Build and deploy autonomous SBOS workers.
version: 1.0.0
author: Brian/Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Autonomous Worker Architecture

Last updated: 2026-09-13

## Worker Anatomy

Discovery → Scoring → Decision → Execution → Logging → Repeat

1. **Discovery**: Scan logs/alerts for anomalies
2. **Scoring**: Assess confidence + revenue context via call_llm()
3. **Decision**: ≥90% confidence → autonomous; else → escalate to Altair
4. **Execution**: Systemd restart, config edit, API call, DB write, ticket creation
5. **Logging**: Write to `altair.issues`, `successbrian_os.tasks`, `altair.second_brain`

## Confidence Threshold Model

| Confidence | Action | Escalation |
|------------|--------|------------|
| ≥ 90% | Autonomous | Altair decides |
| 70-89% | Escalate | Altair with context |
| < 70% | Escalate | Altair with question |
| Spending | Always escalate | Brian (never autonomous $) |

## Systemd Service Pattern

**EnvironmentFile is REQUIRED** — API keys unavailable otherwise. Use --quick-scan primary mode. Log to journald: verify with `journalctl -u <service>`. Restart=always, RestartSec=30.

## Testing

1. Syntax: `python3 -m py_compile worker.py`
2. Scan: `KILOCODE_API_KEY=... python3 worker.py --quick-scan 2>&1 | tail -20`
3. Journal: `journalctl -u <service> --since "5 min ago" | grep -E "Created|Escalated|Action"`
4. DB: Verify `altair.issues`, `successbrian_os.tasks`, `altair.second_brain`
5. Errors: grep for constraint violations, NULL errors, connection failures

## Key Pitfalls

### PITFALL 1: Always verify live DB schema before writing SQL
```sql
SELECT column_name FROM information_schema.columns
WHERE table_schema='public' AND table_name='<table>' ORDER BY ordinal_position;
```
Key mismatches (Sep 2026): `system_operations_log` uses `payload` not `details`; `successbrian_os.tasks` not `sbos_tasks`; `altair.knowledge_bridge` missing `target` column vs `public.knowledge_bridge`.

### PITFALL 2: Check constraints before inserting
- `sbos_goals.priority` accepts only: critical/high/medium/low (lowercase)
- NEVER insert 'T1','T2' — translate to lowercase words
- `altair.issues.assigned_to` cannot be NULL
- `altair.issues.title` = varchar(200), keep under 150 chars

### PITFALL 3: Field length limits
- Titles: varchar(200) for goals, projects, issues
- IDs: use `f"{prefix}-{timestamp % 10000:04d}-{random.randint(100,999)}"` — NOT full timestamps

### PITFALL 4: Load API keys in systemd environment
EnvironmentFile MUST be set in service file or keys unavailable.

### PITFALL 5: Custom LLM calls fail — use inference_router.py
Direct urllib hits 429s/timeouts. Use: `from inference_router import InferenceRouter`

### PITFALL 6: Workers should NOT set business tiers/priorities
Workers discover and emit context. Altair/Monetization decides tiers.
```python
# CORRECT: Emit context, use defaults
finding["revenue_context"] = self._get_revenue_context(finding)
finding["suggested_priority"] = "T3"  # DEFAULT not decision
finding["suggested_tier"] = "standard"  # DEFAULT not decision

# WRONG: Worker decides business impact
finding["tier"] = revenue_router.classify(finding)
```

## Architecture: Specialized Workers vs Monolithic Agent

**CONSOLIDATED PATTERN (Sep 2026): 5 Core Workers, not 15+ scattered agents.**

Specialized workers > generalist agent. Watch sprawl — if >7 workers, collapse under shared orchestration. Each worker: 1-3 projects, 3-9 tasks max.

### The 5 Core Workers (Production Architecture)

| Worker | Goal ID | Purpose | Owner | Intelligence Growth (Hourly) |
|--------|---------|---------|-------|------------------------------|
| **1. Orchestrator** | 130 | Discovery + revenue scoring + routing. Event-driven (Redis pub/sub) with 15-min heartbeat fallback. Escalates to Altair ≥90%. | altair | Learns which findings → revenue impact; auto-adjusts scoring weights; tracks routing accuracy |
| **2. Executor** | 131 | Actually fixes things: SSH/sudo (service restart, config edit, migration, patch, health verify); Proxmox VM provisioning; Ansible service deployment (PostgreSQL, Redis, Ollama, Hermes); Fix pattern library (issue→fix→success/failure). | altair | Builds fix-pattern library; auto-suggests fixes for recurring issues |
| **3. Content Suite** | 132 | Single agent, 6 outputs: SEO research (keywords, gaps, clusters, SERP); Social strategy (X, LinkedIn, Threads, Bluesky, Mastodon); Video production (script→voiceover→visuals→edit→thumbnail→upload); Newsletter (curate→segment→A/B→send); Podcast booking (find→pitch→book→clips); Community (moderate→events→FAQ→advocates). Fed by content_monolith + dealsdesk + crypto_intel + revenue_metrics. | altair | Tracks engagement per topic/platform; auto-optimizes content mix; learns what drives traffic/revenue |
| **4. Knowledge Curator** | 133 | Unifies Librarian + AnythingLLM Cleanup. Intel ingestion (dumps→entities→taxonomy→second_brain); Contradiction resolution (cross-source, time-decay); 14-day freshness cadence; AnythingLLM maintenance (audit, rebuild indexes, validate embeddings, optimize storage, archive); Obsidian vault sync. | librarian | Builds entity graph; tracks source reliability; auto-updates skills from verified findings |
| **5. Revenue Suite** | 134 | Unifies Revenue Monitor + Affiliate/JV Manager + Contact CRM. Production pipeline monitor (hourly revenue, deals, velocity; alerts on drops >20%, stalls >4h, zero-revenue hours); Affiliate/JV tracker (6+ programs, commission cascades, promotional calendars, cross-promo); Contact CRM (unified DB: leads/partners/affiliates/downline/vendors/press; auto-enrichment; next-action engine; outreach scheduler). Escalates to Monetization Manager + Meghan. | meghan-alpha | Correlates pipeline events with actions; predicts revenue from leading indicators; optimizes outreach timing |

## Anti-Sprawl Rule (Sep 2026)

**If creating >7 worker goals, STOP and consolidate.**

The session that created 31 goals (83-113) then collapsed to 5 (130-134) proves the pattern:
- 17 individual agent goals cancelled (social, SEO, video, AnythingLLM, librarian, CRM, podcast, newsletter, community, deal sourcing, infra provisioning, A2A health, MLM downline, compliance, model optimizer, lead enrichment, affiliate/JV)
- 5 core workers absorb all capabilities with shared orchestration
- Each core worker has clear boundaries, single owner, 3 projects / 9 tasks max

## Auto-Repair Loop (Required — Sep 2026)

Workers must close the loop: detect → fix → verify → complete. Detect-and-log-only is a failure mode.

### Pattern
1. **DETECT**: Scan logs/alerts for known failure patterns (e.g., UUID vs integer mismatch, attribute errors on list/str).
2. **FIX**: Apply canonical fix from fix-registry (e.g., cast integer to UUID, handle list vs dict access).
3. **VERIFY**: Re-run the operation that failed; confirm success via exit code or log check.
4. **CLOSE**: Update the originating task to `completed` with outcome note; write to second_brain.

### Anti-Pattern
- Detect → Log → "Execute: Resolve: Stalled: ..." → "Logged for manual execution" (no fix attempted).
- Escalate to Altair without first attempting the fix when confidence ≥90%.

### Example: Purchase Workflow UUID vs Integer
- **Problem**: `WHERE deal_id = 800127` where `deal_id` column is UUID.
- **Fix**: Change to `WHERE deal_id = 800127::uuid` or join via `flip_ledger` correctly.
- **Verification**: Run the query; ensure zero rows of "operator does not exist" error.
- **Outcome**: Task closed with note "Fixed: UUID vs integer type mismatch in purchase_workflow".

### Implementation
```python
if confidence >= 0.90:
    fix_commands = get_fix_from_registry(problem_pattern)
    if execute_fix(fix_commands):
        update_task_status(task_id, 'completed', note=f"Fixed: {problem_pattern}")
        write_second_brain(topic=problem_pattern, category='fix', content='Applied fix', confidence='high')
    else:
        escalate_to_altair(problem_pattern, fix_attempted=True)
else:
    escalate_to_altair(problem_pattern, confidence=confidence)
```

See `references/auto-repair-pattern.md` for the full pattern spec.

### Lyra — Hermes Agent + SBOS Modules (Sep 14, 2026)

**Lyra is NOT a custom-coded agent.** She remains a Hermes Agent (SOUL.md, model, A2A, huddles, dreams, cron all unchanged). Custom SBOS integration modules were added at `~/.hermes/profiles/lyra/scripts/sbos/` that she calls directly via `hermes exec -e`.

**Pattern:** Hermes brain (reasoning, escalation, dreams) + custom hands (15-min execution, sub-second, no LLM dependency).

| Module | Purpose |
|--------|---------|
| `sbos_db.py` | DB connection pool (pgBouncer, PGPASSWORD env) |
| `health_check.py` | 15-min health check |
| `fix_registry.py` | Execute fix-registry entries |
| `systemd_control.py` | systemd unit control |
| `gateway_control.py` | Gateway health/restart |
| `kanban_operate.py` | Kanban operations |
| `config_operate.py` | Config read/write |
| `alert_escalate.py` | Brian/Meghan escalation |

**PITFALL:** When extending Lyra, add Python modules to `~/.hermes/profiles/lyra/scripts/sbos/`, NOT core Hermes tools. The Hermes agent layer (A2A, dreams, huddles) stays; only the execution layer is custom-coded. See `LYRA-SBOS-INTEGRATION.md` for the full architecture.

### Architecture Flow

```
Event (Redis pub/sub) → ORCHESTRATOR (scores + routes) 
    ├─> EXECUTOR (fixes: SSH, Proxmox, Ansible, verifies)
    ├─> CONTENT SUITE (produces: SEO, Social, Video, Newsletter, Podcast, Community)
    ├─> KNOWLEDGE CURATOR (ingests, resolves, freshens, syncs)
    └─> REVENUE SUITE (monitors, tracks affiliates, manages CRM, predicts)
```

**Escalation:** All route to Altair at ≥90% confidence (except Revenue Suite → Meghan for critical). Brian only for spending.

## Escalation Pattern

Escalation to Altair must include: revenue_context, suggested_priority (default), suggested_tier (default), evidence, confidence score, threshold (0.90), brian_question flag.

## SBOS Goal/Task Creation Pattern

Goal (sbos_goals) → 3 Projects (sbos_projects) → 3-9 Tasks (tasks). Categories: infrastructure, income, outbound, stalled_service, technical. Priority: critical/high/medium/low (lowercase only).

## Second Brain Writing

After every action: topic (kebab-case), category (workflow/decision/incident/pattern/learning), content, confidence, source, verification, expires_at (90d default), tags. If a task resolved a recurring error, the content must record the root cause and the fix applied, not just the error text. Example: `purchase_workflow UUID vs integer mismatch fixed by casting deal_id integer to UUID`.
