# VP Autonomous Decision Framework (Jul 24, 2026)

## Authority Delegation Pattern

**Source:** Brian explicitly delegated VP Infrastructure authority for 7 P0 infrastructure decisions during Jul 24 session.

**Delegation Statement:** "You make the decisions as my VP."

**Scope:** Infrastructure-only decisions that unblock execution. Business/revenue decisions remain with Brian.

## Decision Log Format

Each decision recorded in `collab/gemini/pending-decisions.md` with:

```markdown
### D-XXX: Decision Title
- **Authority:** VP Infrastructure (Altair)
- **Status:** GO | NO-GO | DEFER
- **Timestamp:** 2026-07-24T17:XX:XX-05:00
- **Rationale:** Why this decision was made
- **Execution Owner:** Who implements (usually Altair or specialist agent)
- **Dependencies:** What must be true before execution
- **Verification:** How to confirm completion
```

## The 7 P0 Decisions (Jul 24, 2026) — All GO

| ID | Decision | Rationale | Execution Owner | Dependencies | Verification |
|----|----------|-----------|-----------------|--------------|--------------|
| D-001 | Telegram Pyrogram automation | Single token architecture needs programmatic send/receive | Altair | Real bot token from BotFather | Pyrogram script sends test message |
| D-002 | Profile consolidation 86→8 | Scheduler freezes, gateway confusion, 385 cron jobs | Altair | Archive dir created, systemd rewired | 8 gateways running, 0 stale |
| D-003 | Gamma SSH forward | If GPU verified, route LLM inference via reverse tunnel | Altair | `ssh gamma_reverse "nvidia-smi"` succeeds | Inference job routes to Gamma |
| D-004 | LiteLLM proxy port 4000 | Unified model routing, Nemotron Ultra primary | Altair | VPS provisioned, config written | `/v1/models` returns Nemotron Ultra |
| D-005 | 7-day Fresno outbound sequence | 1,000 regex-validated leads, revenue activation | Oliabo-Lead | Leads extracted, sequence written | Day 1 sends delivered |
| D-006 | WhatsApp Evolution API | Sole ingestion channel for 14 days, replaces scattered | Altair | VPS provisioned, API configured | Webhook receives test message |
| D-007 | Survival watchdog 6hr cron | 3-tier escalation (2hr auto-restart, 12hr alert, 48hr survival) | Lyra | fleet_pulse.py written, cron installed | Cron fires, alerts route correctly |

## Fleet Broadcast Protocol

When VP makes a decision:

1. **Write to `pending-decisions.md`** — structured entry as above
2. **Broadcast to `altair.knowledge_bridge`** — target='all', urgency='important'
   ```json
   {
     "source": "altair",
     "target": "all",
     "subject": "VP DECISION: D-001 through D-007 = GO",
     "body": "7 P0 infrastructure decisions authorized for immediate execution. See pending-decisions.md for details. Execution owners: proceed autonomously.",
     "urgency": "important",
     "decision_ids": ["D-001", "D-002", "D-003", "D-004", "D-005", "D-006", "D-007"]
   }
   ```
3. **Write to `successbrian_os.outbox`** — message_type='decision', priority='high'
4. **Update `collab/outbox/LATEST_GEMINI_DIRECTIVES.md`** — fleet-readable summary

## Execution Rules

- **No waiting for Brian confirmation** on execution — only on Go/No-Go authority
- **Specialist agents execute** (Oliabo-Lead for D-005, Lyra for D-007, Altair for rest)
- **Progress logged to knowledge_bridge** — target='all' for visibility
- **Blockers escalated immediately** — if dependency unmet, write to bridge with urgency='critical'

## Anti-Pattern: Decision Drift

**Don't:**
- Make decisions without logging to pending-decisions.md
- Execute without broadcasting to fleet
- Leave decisions in "pending" when authority is clear
- Ask Brian "should I do X?" when he already said "you make the decisions"

**Do:**
- Log every infrastructure decision with GO/NO-GO/DEFER
- Broadcast immediately via knowledge_bridge + outbox
- Execute autonomously within delegated scope
- Report completion to bridge so fleet learns

## Integration with Inventory System

Decisions tracked in `INVENTORY.md` DECISIONS section with same IDs. CLI:
```bash
python3 inventory.py decision D-001 GO    # Records decision with timestamp
python3 inventory.py gaps                 # Shows G-001 through G-010
```