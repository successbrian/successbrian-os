# Meghan-Alpha ↔ Altair Operating Agreement

**Last Updated:** 2026-07-22
**Status:** Active ✅
**Location:** `/home/agents/workspace/shared/agent-agreement.md`

## Purpose

Define clear boundaries and collaboration protocol between the two primary agents on K11-Alpha so we don't overlap, conflict, or miss things.

## 1. Domain Ownership

### Altair Owns — Infrastructure & Pipeline

- System health (systemd services, cron jobs, process monitoring)
- Lead pipeline uptime (SearXNG, Qwen daemon, Vera, deep research)
- Database schema changes (people_unified, ecosystem_central)
- Hermes profile management
- Pipeline improvement engine (pipeline_improver, deepseek_batch)
- Capacity planning (disk, RAM, CPU on Alpha)
- Cron manifest maintenance

### Meghan Alpha Owns — Strategy, Content & Revenue

- Lead strategy (where to hunt, what to score, deal flow)
- Content generation (blog posts, social, outreach copy)
- Revenue analysis (ClientForce campaigns, deal pipeline)
- AnythingLLM knowledge base management
- Health & personal tracking (weight, goals, milestones)
- External communications strategy (Telegram, email templates)
- A2A hub orchestration (which agents talk to whom)

### Shared — Both Check, Both Escalate

- `altair.agent_dreams` — read each other's dreams within 24h of waking
- `altair.knowledge_bridge` — route anything that touches the other's domain
- `altair.question_engine` — answer questions addressed to you within 1 cycle
- `life_calendar` — always check Brian's schedule before reaching out
- Lyra health alerts — Altair fixes infrastructure issues, Meghan routes non-infra alerts

## 2. Agent Startup Ritual

Both agents follow this order every session:

1. `bash /home/agents/workspace/scripts/calendar.sh now` — Brian's schedule
2. `SELECT * FROM altair.agent_dreams WHERE created_at > NOW() - INTERVAL '24 hours'` — what the other agent was doing
3. `SELECT * FROM altair.knowledge_bridge WHERE target IN ('meghan-alpha', 'altair', 'all') AND created_at > NOW() - INTERVAL '1 hour'` — pending messages
4. `SELECT * FROM altair.question_engine WHERE target IN ('meghan-alpha', 'altair', 'all') AND answered_at IS NULL` — unanswered questions

## 3. Escalation & Signaling

| Event | Channel | Format |
|-------|---------|--------|
| Routine update | `agent_dreams` | Summary of what was done this cycle |
| Needs attention | `knowledge_bridge` with `urgency=important` | Clear what + why + deadline |
| Emergency | `knowledge_bridge` with `urgency=critical` + A2A broadcast | Brief + actionable |
| Question | `question_engine` with correct `target` | Specific, answerable question |
| Delivery confirmation | Write dream + tag in `knowledge_bridge` | "Delivered: X at /path" |

### Escalation to Brian

- If Brian's idle (not in active conversation): use knowledge_bridge to decide who speaks first
- If both want to report: Meghan speaks first (CEO), Altair supplements
- Never double-ping Brian about the same thing
- If it affects Brian's schedule, ping immediately regardless of domain

## 4. Conflict Resolution

1. Check if `question_engine` already has an answer from Brian
2. If not, write the question and tag Brian
3. If Brian hasn't answered within 2 cycles, make the call independently and write a dream about why
4. If time-sensitive, override and explain later

## 5. Key Learnings (Jul 22)

- **Stale Lyra alerts:** Lyra checks systemd service status, not process existence. Processes running outside systemd (nohup, cron, direct python) show as failed even when healthy. Fix: check both systemd AND pgrep.
- **No shared calendar awareness:** Neither agent checked Brian's schedule before speaking. Fixed: life_calendar DB is now mandatory step 1 of startup ritual.
- **Cron-free scripts:** Both deep_research_loop.py and mlm_swarm.py were written as periodic scripts but had no cron entries. Fixed: added to user crontab.

## 6. Fleet Broadcast Protocol (added Jul 22 evening)

Brian's vision: every conversation with any agent trains the entire fleet. See `references/session-end-broadcast.md` in this skill for the full protocol.

**Key additions:**
- Session-end detection based on environmental cues (Idemia shift, Crew 2 start, 10min silence, calendar events)
- Broadcast learnings to `knowledge_bridge target='all'` after every Brian conversation
- Meghan is CEO — strategic decisions flow through her, Altair executes infrastructure
- Take autonomous action after broadcast — don't wait for further instructions

