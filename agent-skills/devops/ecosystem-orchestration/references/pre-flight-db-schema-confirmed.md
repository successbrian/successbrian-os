# Pre-Flight DB Schema — Confirmed Snapshot (Aug 18, 2026)

## ⚠️ Aug 27, 2026 RE-VERIFIED (Altair, 02:15am shift)

**agent_dreams is now split across THREE databases with different schemas:**
- `llm_trainer.agent_dreams` — 1,757 rows, OLD schema (no `agent` column; legacy).
- `altair.agent_dreams` — 115 rows, columns `(agent, category, title, created_at, ...)`.
- `ecosystem_central.agent_dreams` — 16 rows, NEW CANONICAL schema `(id, agent, category, training_topic, title, content, key_findings, metadata jsonb, created_at)`. **DealsDesk + Enrichment Specialist write here. Write new dreams here.**

**knowledge_bridge is now split across TWO databases:**
- `altair` DB → `public.knowledge_bridge` — 300 rows, columns `(id, target, source, message, created_at)`. **This is the routing bus agents read** (targets: all/dealsdesk/vera/meghan-alpha/oliabo-lead/lyra/etc.).
- `ecosystem_central` DB → `public.knowledge_bridge` — columns `(id, source_agent, target_agent, message, urgency, created_at)`. free-model-scout + altair-revenue-scan write here.

**Gotcha that cost a full round-trip:** when `psql -d altair`, the table is `knowledge_bridge` (public schema) — do NOT write `altair.knowledge_bridge` (that's schema-qualified and fails). Same for `ecosystem_central.agent_dreams` → just `agent_dreams`. Use unqualified table names.

**INSERT syntax (verified working Aug 27):**
```sql
-- dream (canonical):
psql -d ecosystem_central -c "INSERT INTO agent_dreams (agent, category, training_topic, title, content, key_findings, metadata) VALUES ('altair','orchestration','topic','title','content','findings','{}');"
-- routing bus:
psql -d altair -c "INSERT INTO knowledge_bridge (target, source, message, created_at) VALUES ('dealsdesk','altair','msg',NOW());"
```

The AGENTS.md session-startup pre-flight references tables that have drifted from the live schema. This is a VERIFIED snapshot against the `people_unified` DB (`sudo -u postgres psql -d people_unified`). Re-verify via `information_schema` before trusting it — the schema drifts every few days, so treat this as a starting point, not gospel.

## Schedule

- Script: `bash /home/agents/workspace/scripts/calendar.sh now` — NOT `check_brian_schedule.sh` (that path no longer exists).
- Queries `life_calendar.events` in the `people_unified` DB (an earlier generation used `calendar.effective_day` in an `altair` DB).
- Known bug: recurring all-day events (e.g. "VA Appointment (Third Tuesday)") print N times — the recurring-event UNION ALL fires once per match with no dedupe. Dedupe visually; don't trust row counts.

## Agent Dreams

- Table: `altair.agent_dreams` (NOT `public.agent_dreams`).
- Columns: `id, from_agent, category, title, dream_summary, dream_findings jsonb, hard_questions jsonb, money_ideas jsonb, flags_for_human bool, created_at`.
- A second copy lives at `lead_scraper.agent_dreams`.

## Knowledge Bridge

- Table: `public.knowledge_bridge` (NOT `altair.knowledge_bridge`).
- Columns: `id, agent_name, intel_type, severity, title, summary, full_report, source_urls text[], raw_data jsonb, processed_at`.
- This is an intel-BROADCAST table keyed by `agent_name`. It no longer has the `target/source/message` routing columns that older docs describe — the targeted-routing mechanism has drifted. Re-verify before relying on targeted routing.

## Question Engine (CORRECTED Aug 24, 2026)

- `altair.question_engine` DOES exist — but in the **`altair` DATABASE** (not `people_unified`), under schema `altair`.
- Columns: `id, question, target varchar(50), created_at, answered_at` (NO `from_agent` column).
- `people_unified.altair` holds only `agent_dreams` — question_engine lives in a DIFFERENT database. The AGENTS.md "query altair.question_engine" step is valid, but you must target the `altair` DB: `sudo -u postgres psql -d altair -c "SELECT ... FROM altair.question_engine WHERE answered_at IS NULL"`.
- Live example (Aug 24): one unanswered question targeted at `altair` (id 3, Aug 20) — do NOT skip this check.

## Retired / Nonexistent (skip these in pre-flight)

- `altair.agent_heartbeat` — DOES NOT EXIST (the `people_unified.altair` schema holds only `agent_dreams`).

## A2A Inbound (live delivery path)

- Files: `~/.a2a-alert` (flag) + `~/A2A-INBOX.md` (message body). Read both, then `rm` both to clear.
- This is separate from the bridge tables above — it's the realtime delivery channel.
