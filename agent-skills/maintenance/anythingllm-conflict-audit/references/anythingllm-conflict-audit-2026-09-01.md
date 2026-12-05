# AnythingLLM Conflict Audit — 2026-09-01

## Current Reality Verified
- A2A hub (`agents/list`): 18 agents active, all heartbeats < 2 min. (The directive said "7 agents" — that was the latest distill's "Agents processed: 7" count, NOT fleet size.)
- `leads_db`: EXISTS (`SELECT current_database()` → `leads_db`).
- Profiles: 44 on disk.
- Hardware floor: R730 (R720/DDR3 deprecated for 24/7), mini-PC fleet standard.

## New-pattern scan results
`grep` across `workspace-files/` for `R720|DDR3 server|gamma-pipeline|mechanical dream|A2A only|no PostgreSQL`:
- `R720`/`DDR3` → `daily-distill-2026-08-17.md`
- `gamma-pipeline`/`mechanical dream` → only `altair-dreams/` (self-referential, excluded)
- `A2A only` → none
- `no PostgreSQL` / "does not exist" → `daily-distill-2026-08-17.md` + `ecosystem-knowledge-2026-08-18.md`

## Conflicts queued
1. **#465** — `daily-distill-2026-08-17.md`: false "leads_db database DOES NOT EXIST" + `R720xd`/DDR3 live-deal ref + 20× duplicate "vera STALE" heartbeat-spam (vera is ACTIVE).
2. **#466** — `ecosystem-knowledge-2026-08-18.md`: false "leads_db database DOES NOT EXIST" (gotbackup backlog note).

## Verified write paths (corrections)
- **questions**: `ecosystem_central.public.questions` (auto-increment id; this run landed #465–466).
- **action_items**: `ecosystem_central.altair.action_items` — schema `altair`, NOT `public`. Columns: `id` (serial), `issue_id`, `action` (NOT NULL), `owner`, `deadline`, `status` ∈ {pending,completed}, `huddle_session_id`, `created_at`, `updated_at`. No `worker_type` column.
- **Brian escalation**: `public.successbrian_outbox` (`agent`, `message_text`, `urls`, `priority`, `telegram_message_id`, `telegram_chat_id`, `created_at`). `priority=1` → altair gateway forwards to Brian.
- Prior conflicts **#453/#454** (gamma_setup_brief + housekeeper cluster) are now `answered` — Brian is actively working the queue.

## Dollar-quoting note
The multi-clause INSERT used `$q$...$q$` dollar-quoting for `question_text` (and `$a$`/`$m$` for action/outbox text) to avoid nested-quote escaping. This is cleaner than backslash-escaping inside `psql -c` one-liners.
