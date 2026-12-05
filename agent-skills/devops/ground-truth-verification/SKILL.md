---
name: ground-truth-verification
description: Verify external-LLM SQL/schema claims against the live DB.
version: 1.0.0
category: devops
tags: [verification, schema, sql, ground-truth, hallucination, external-model]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ground-Truth Verification (external model claims)

## Trigger

Brian (or another agent) hands you SQL, DDL, schema, architecture, hardware, or pricing claims produced by an external model — Gemini Pro, DealsDesk on Nemotron, any non-local LLM — and asks you to execute them, trust them, or build on them.

## Core Rule

An LLM without database access CANNOT know your schema. It will confidently invent plausible column names, table names, database names, indexes, and even which machine hosts a service. Treat every claim as a HYPOTHESIS to verify against the live system — never as fact.

Altair's role is ground-truth verifier, not blind executor. Verify everything, then execute.

## Verification workflow

1. Identify every concrete claim: column names, table names, schema/database names, index names, host/IP, port, service state, hardware location.
2. Verify each against the live system BEFORE executing anything:
   - Columns/tables: `\d <schema>.<table>` or `SELECT column_name FROM information_schema.columns WHERE table_schema=... AND table_name=...`
   - Indexes: `SELECT indexname, indexdef FROM pg_indexes WHERE schemaname=... AND tablename=...`; check `pg_index.indisvalid` to catch INVALID indexes.
   - Index usage: `pg_stat_user_indexes` (`idx_scan`) to distinguish actively-used from dead/duplicate indexes before dropping any.
   - Databases: `\l` or `SELECT datname FROM pg_database` — distinguish DATABASE vs SCHEMA vs TABLE; they are three different levels.
   - Live services: `ss -tlnp`, `systemctl list-units --state=running`, `ps`.
   - Hardware state: query `ai_inventory` (or the relevant table), not the model's prose.
3. Dry-run any SQL (`BEGIN; ... ROLLBACK;`) before committing.
4. Report the mismatch explicitly: "the model said X, the live schema is Y."

## Known failure modes (all observed Aug 2026)

- **Hallucinated columns** — DealsDesk invented `name`, `target_price_min`, `architecture_json`, and `ON CONFLICT (name)` for tables that don't have those columns; its SQL would error on every statement.
- **DB vs schema vs table confusion** — "people_unified" is a DATABASE (245 GB), not a schema or table; the hot table is `people.people` inside it. Conflating the three levels wastes queries and produces wrong targets.
- **Stale reference target** — cron SQL pointed at `-d altair` (stale 70-row table) when the live table lived in `ecosystem_central` (157 rows). Verify the DB name, not just the table name.
- **Dropped column** — `assigned_to` was dropped from the live `action_items`; only `worker_type` remains. A query referencing the dropped column silently returns wrong/empty results.
- **Wrong hardware premise** — advice assumed the DB ran on the "MACO (24GB RAM)" when it actually runs on K11-Alpha (90GB). Verify WHERE something runs before trusting migration advice.
- **Cross-DB schema divergence on the SAME table name** — there are two `altair.knowledge_bridge` tables with different schemas. NEW `ecosystem_central.altair.knowledge_bridge` has `sender`/`target`/`subject`/`body`; OLD `llm_trainer.altair.knowledge_bridge` has `from_agent`/`to_agent`/`category`/`title`/`detail`/`actionable`/`status`. Cron prompts authored against the old schema fail silently when pointed at the new DB (column does not exist). Same applies to `agent_dreams`: NEW uses `dream_type`/`summary`/`details`/`metrics`; OLD uses `category`/`summary`/`key_findings[]`/`dream_at`/`mood`/`next_dream_focus`/`full_log`. **Pattern fix:** when a prompt mentions `to_agent`, `category`, `detail`, `actionable`, `dream_at`, or `from_agent`, query `llm_trainer` first; when it mentions `sender`, `target`, `subject`, `body`, `dream_type`, query `ecosystem_central` first. See `cron-monitoring-reference/references/real-estate-lead-cron-2026-09-01-block5-session.md` for the full verification procedure.

## Pitfalls

- `IF EXISTS` masks hallucinated names: `DROP INDEX IF EXISTS <fake_name>` silently no-ops and looks successful. Always confirm the name actually exists before assuming the statement did anything.
- A config table can EXIST yet be read by NO code. `grep -r <tablename>` the codebase before assuming the table drives behavior (e.g. `sourcing_strategies` had 37 rows but zero code references).
- After fixing, verify behaviorally: re-run the query, confirm row counts, and send a real test through the actual delivery path (e.g. `send_tg.py`), not just a syntax check.
- A model's *domain knowledge* (specs, prices, TOPS) can be excellent while its *local truth* (schema, host, column names) is pure hallucination. Salvage the good parts, discard the invented schema.
- **Assuming schema from documentation or history**: Even if you think you know the table/column names from skill documentation, conversation history, or previous sessions, ALWAYS verify against the live system with `\d` or `information_schema.columns`. Schemas evolve, and your mental model can become outdated. In Sep 2026, CryptoStreemz queries repeatedly failed because assumed columns such as `system_name` and `stream_id` did not exist; the live `money_flow` schema used `system`, `id`, and `category` instead.
- **Never retry an assumed schema in a loop**: After one concrete schema error, stop issuing variant queries. Inspect the table with `\d` or `information_schema.columns`, update the query, and only then continue. Repeating failed SELECTs wastes calls and delays the actual audit.
