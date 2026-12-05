---
name: second-brain-write-patterns
description: Verified schemas and write patterns for second-brain tables.
tags: [second-brain, database, schema, writes, cron]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Second-Brain Write Patterns

Verified table schemas for writing to the SuccessBrian ecosystem database. All tables in `public` schema (NOT `altair`). Connection: `psql -h localhost -U successbrian -d altair` (TCP — Unix socket peer-auth fails; see `references/psql-connection-method.md`)

**Schema topology (verified 2026-09-26)**: there are THREE `second_brain` tables — do not assume one is canonical:
- `ecosystem_central.altair.second_brain` — the LIVE shared one (modern schema: `topic`,`content`,`confidence`,`source`,`verification`,`confirmed_at`,`expires_at`,`session_id`,`tags` + GIN tag index + `updated_at` trigger). Actively written by the fleet.
- `altair.public.second_brain` — legacy/parallel copy (~1200 rows). Same columns plus `access_count`/`last_accessed_at`/`last_reviewed_at`; no `updated_at`.
- `ecosystem_central.public.second_brain` — exists but DIFFERENT schema (no `confirmed_at`).
To make a fact reach all agents, write to BOTH `ecosystem_central.altair.second_brain` AND `altair.public.second_brain`. The `brian_decisions` table (in `altair` DB) is owned by `postgres` with NO grants — successbrian cannot read/write it. For brian-locked rules use `ecosystem_central.public.decision_registry` instead.

**CRITICAL**: Use file-based INSERTs for any content >200 chars in cron context. Write SQL to `/tmp/insert.sql` with single-quoted heredoc, then `psql -f`. Inline `-c` fails on parentheses and special chars.

## public.second_brain
| Column | Type | Notes |
|--------|------|-------|
| topic | text | unique label, e.g. `reverification-YYYY-MM-DD-HH` |
| category | text | reverification, lesson, pipeline_state, etc. |
| content | text | the fact |
| confidence | text | high/medium/low |
| source | text | where it came from |
| verification | text | direct_query, web_search, brian_confirmed, cross_agent, inference, ticket_resolution |
| expires_at | timestamp | NEVER set >90d without Brian's approval |
| tags | text[] | searchable keywords |
| session_id | text | which session created it |

**No `verified_by` column** — verification state goes in `verification` column (string).

**Do NOT use `title`, `notes`, `body`, or `text` as column names** — these intuitive names from memory do NOT exist in this table. Correct columns: `topic` (not `title`), `content` (not `notes`/`body`/`text`). Confirmed live Sep 2026 — memory-derived names will fail.

## public.knowledge_bridge (altair)
| Column | Type | Notes |
|--------|------|-------|
| id | integer (serial) | PK |
| source | text | agent sending the message |
| target | text | recipient ('altair', 'meghan-alpha', 'all', etc.) |
| message | text | content body |
| created_at | timestamp with time zone | default now() |
| resolved_at | timestamp with time zone | |
| resolved_by | text | |

**⚠️ SCHEMA DRIFT**: `knowledge_bridge` in `altair` has columns `(id, source, target, message, created_at, resolved_at, resolved_by)` — NOT `source_agent`/`target_agent` (those were an older version). The CRITICAL note below correctly warns about drift. Assumptions about column names from memory or skill files WILL fail.

## public.question_engine_backup
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| question | text | the question |
| target | varchar(50) | who it's for |
| created_at | timestamp | when asked |
| answered_at | timestamp | NULL = still open |

**No `status` column** — open = `answered_at IS NULL`.

## public.agent_dreams
| Column | Type | Notes |
|--------|------|-------|
| id | integer (serial) | PK |
| agent | character varying(100) | nullable |
| category | character varying(50) | nullable |
| training_topic | character varying(200) | nullable |
| title | character varying(200) | nullable |
| content | text | NOT NULL |
| key_findings | text | nullable |
| metadata | jsonb | nullable — MUST be valid JSON (e.g. `'{"run":"2026-09-19"}'`), not a bare string |
| created_at | timestamp | default now() |

**No `tags` column. No `session_id` column. No `epoch` column.** Structure via `agent`+`category`+`key_findings`/`metadata`.

**Verified Sep 19 2026 via `\d public.agent_dreams`:** `training_topic` is `character varying(200)`, NOT integer. `key_findings` is `text`, NOT jsonb. `metadata` is jsonb.

## public.recheck_registry
**Does NOT exist** (confirmed 2026-09-18). Cron must proceed without it. Flag for DB creation.

## CRITICAL: Always Verify Live Schema Before Writing

**Skill column documentation can be WRONG.** The `knowledge_bridge` table in `ecosystem_central` has columns `(id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by)` — NOT `target/source/body` as previously documented in this skill. Assumptions about column names from memory or skill files WILL fail.

**ALWAYS run this BEFORE any INSERT against an unfamiliar table:**
```sql
SELECT column_name FROM information_schema.columns 
WHERE table_schema='X' AND table_name='Y' ORDER BY ordinal_position;
```
Try the insert in a dry-run transaction first: `BEGIN; <INSERT>; ROLLBACK;` — if it succeeds, the column names are correct.

**Same problem applies to all system tables across databases.** Schema drift between documented and live state is the rule, not the exception. See `postgres-database-verification` skill for full pre-flight procedure.

## Common Pitfalls
1. `psql` table format truncates at ~2000 chars — use `-t -A` flags, `RIGHT(content, N)`, or `content LIKE '%substring%'` for verification. Always use `-h localhost` not `-h /var/run/postgresql` (peer auth failure) — see `references/psql-connection-method.md`
2. **Always verify schema before long INSERTs** — Check `character_maximum_length` for VARCHAR columns before writing. This session (Sep 19 2026): `second_brain.verification` is `varchar(50)` — a 54-char verification string failed. The `content` column is `text` (unlimited). `verification` values should be short codes like `direct_query`, not long sentences.
3. **HN Algolia REST API is LIVE** while web_search for HN is DEAD. Use `https://hn.algolia.com/api/v1/search?query=...&tags=story&hitsPerPage=N` directly via curl/urllib. Requires `query=` (not `q=`), URL-encode via `urllib.parse.quote()`.
4. `public.*` prefix required — `altair.*` schema does not exist (dream #205 ran under wrong DB context)
5. Long INSERTs in cron → file-based only (single-quoted heredoc to /tmp, then psql -f)
6. `agent_dreams` column mismatch causes INSERT errors — always check `\d` first for new tables
7. **Schema documentation is NOT authoritative** — skill files lag behind live DB changes. Always query `information_schema.columns` before trusting any column name from this or any other skill
8. **Task template keys may conflict with SOUL.md verified knowledge** – Cron task templates may specify stale Redis keys (e.g. `successbrian:outbox`), DB names, or table locations that conflict with SOUL.md's documented corrections. SOUL.md wins. Always cross-check task-specific instructions against SOUL.md's "Script version drift" and "When I Don't Know" sections before executing. This session (Sep 18 2026): task template said `successbrian:outbox`, SOUL.md documented `altair:outbox` as verified key since Sep 17 — pushed to `altair:outbox` per SOUL.md. See `references/task-template-vs-soul-authority.md`.
9. **Database routing matters** — SBOS goals/sbostasks are in `ecosystem_central`, NOT `altair`. Second brain, knowledge_bridge, action_items, agent_dreams are in `altair`. Wrong DB = "relation does not exist." See `references/altair-schema-verified-columns.md` for verified column names across both databases (SOUL.md descriptions frequently don't match actual schema).
10. **Cron delivers JSON templates with embedded assumptions** – When a task gives code snippets with hardcoded values (Redis keys, connection strings, table names), treat them as UNVERIFIED until cross-checked against SOUL.md or live queries. Stale values silently succeed (e.g. Redis LPUSH to wrong key auto-creates the list) — the wrong action looks like a right action without verification.
11. **`second_brain.topic` has NO unique constraint** (either table) — `ON CONFLICT (topic)` fails with "there is no unique or exclusion constraint matching the ON CONFLICT specification". Use a plain INSERT, or `ON CONFLICT (id)` if you already know the id. By contrast `decision_registry.decision_id` IS unique — `ON CONFLICT (decision_id) DO UPDATE` works for idempotent brian-locked rule upserts.
