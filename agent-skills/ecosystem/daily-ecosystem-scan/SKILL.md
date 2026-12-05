---
name: daily-ecosystem-scan
description: Daily scan execute fixes surface decisions.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Daily Ecosystem Scan

## Model
1. Scan ecosystem (DB, GitHub, A2A, revenue, content, infra)
2. Execute 90%+ fixes directly (deterministic)
3. Surface only Brian decisions
4. Write to correct tables

## The 6-Question Daily Assessment

Every day at 00:05 CDT, the ecosystem runs the 6-question assessment (cron job `b40e0acdb582`). This is the MOST IMPORTANT daily process — the ecosystem cannot improve without knowing its own state.

1. **What do I know?** — Verified facts, confirmed data, evidence-based statements
2. **What do I need to know?** — Gaps, unknowns, missing information blocking decisions
3. **What is working well?** — Systems performing, pipelines flowing, agents delivering
4. **What is not working well?** — Failures, stalls, bottlenecks, dead systems
5. **What is missing?** — Resources, capabilities, data, people needed
6. **How can we make {each system} better?** — Concrete improvement actions per system

### Output
- Second brain: `daily-assessment-{date}` (all 6 findings, confidence ≥ 0.90)
- Action items: Q5 gaps + Q6 improvements → correct worker types
- KB broadcast: critical findings (especially Q4)
- Agent dreams: critical infrastructure findings
- Brian decisions: only items <90% confidence or requiring authority

### Records
- Framework: `memory/daily-ecosystem-assessment.md`
- First assessment: Sep 19 2026
- Column name traps: `references/column-name-traps.md` — known incorrect column names from SOUL.md/memory, always verify with `\d` first
- Ecosystem Central schema: `references/ecosystem_central-table-schema-discovery.md` — verified column names for ecosystem_central.altair tables discovered 2026-11-02

## Execute 90%+
- Archive stale content_queue items (>7d, draft/blog_lead_review)
- Activate content_ideas (new → active)
- File action_items with priority enum now/next_session/this_week/someday (NOT high/medium/low)
- Write plan to second_brain (confidence >=0.90, session_id tagged)
- Dream to agent_dreams, KB broadcast
- **Blogging system: NEVER optimize for revenue directly** — revenue is a byproduct. Blogging direct goals: content creation, publication cadence, audience growth, authority, ecosystem visibility. Quality content → audience → authority → revenue follows naturally. Revenue metrics belong to DealsDesk and other VP domains.

## Daily GitHub Repo Improvement (Cron Workflow)
When running as a scheduled daily job (e.g. SBOS Initiative 32), follow this loop:
1. **Pull latest** — `git pull origin main`
2. **Survey** — `py_compile`, check for TODO/FIXME/HACK markers, verify README matches code surface, check for dead params/functions
3. **Identify ONE safe improvement** — bug fix, doc correction, or small feature (no private alpha data)
4. **Implement** — edit, commit with descriptive message
5. **Verify** — `py_compile` clean, SQL-logic tests pass (ad-hoc script without live DB if blocked)
6. **Push** — `git push origin main`
7. **Log** — append entry to `docs/IMPROVEMENTS.md` with date, what changed, why it matters

## Critical Schema
- action_items: description NOT title; priority enum only
- second_brain: topic NOT title
- content_ideas: search_volume is TEXT
- **Cross-DB queries fail** — `ecosystem_central.public.initiatives` errors with "cross-database references are not implemented". Must use separate `psql -d <db>` connections for each database. Never embed cross-DB references in a single SQL statement.
- **Table location convention**: Tables live in `public` schema within their own DB. When querying from DB `altair`, use `public.second_brain` (NOT `altair.public.second_brain`). When querying from DB `ecosystem_central`, use `successbrian_os.sbos_goals`. The DB name is NOT a schema prefix.
- **Massive table aggregation timeout**: `people_unified.people` has 214M+ tuples. `GROUP BY enrichment_state` and similar aggregations will timeout. Use `SELECT reltuples::bigint FROM pg_class WHERE relname='people' AND relnamespace = 'people'::regnamespace` for fast row estimates instead of aggregation queries.

## SCHEMA DISCOVERY RULE (2026-10-28 — CRITICAL)
- **ALWAYS start with `\\d table_name` or `information_schema.columns` query** before any SELECT. Column names drift between schemas — never trust column names from SOUL.md or memory.
- The `altair` DB is the default database for queries. Never assume `ecosystem_central` or `people_unified` are queryable — they exist as databases but may fail.
- Tables live in `altair` (schema: `altair`, `public`) and `ecosystem_central` (schema: `public`) — verify with `information_schema.tables` first.
- Common column name traps: `content` NOT `content_preview` (second_brain), `message` NOT `content` (knowledge_bridge), `system_name` NOT `service_name` (monitoring_system_health), `component`+`kpi_name` NOT `metric_name` (system_kpis), `pipeline_name` NOT `service` (production_alerts), `last_verified_at` NOT `expires_at` (recheck_registry), `created_at` NOT `queued_at` (content_queue).
- Write permissions: `public.knowledge_bridge` UPDATE denied for successbrian user. KB resolution requires Brian authority or superuser.
- Column type matters: `confidence` is `character varying` NOT numeric — compare as string ('high', 'low'). `category` is `character varying` in second_brain.

## INSERT SCHEMA REQUIREMENTS (2026-11-05 — CRITICAL)
- **`altair.altair.second_brain`**: `topic` column is NOT NULL — required for all INSERTs. Do NOT use `title` or omit it. Columns: id(PI), topic(PI, NOT NULL), category, content, confidence, source, verification, expires_at, tags, session_id, confirmed_at(now), created_at(now).
- **`ecosystem_central.altair.bridge_log`**: `event_type` column is NOT NULL — required for all INSERTs. Columns: id(PI), event_type(PI, NOT NULL), source, target, summary, anythingllm_synced(default false), anythingllm_doc_id, created_at(now).
- Always escape single quotes in SQL strings: `.replace("'", "''")` or use parameterized queries.
- Never embed cross-DB INSERTs — each database needs its own psql connection.

## CONTENT_QUEUE SCHEMA DIFFERENCE (2026-11-05)
- **`altair.altair.content_queue`**: `(id, page_name, keyword, hook, capture_destination, headline, paragraph_1, paragraph_2, paragraph_3, email_form_config, systeme_link, status, marked_for_review, rotation_schedule, created_at, notes)`
- **`ecosystem_central.altair.content_queue`**: `(id, page_type, title, slug, bait_keyword, switch_hook, headline, body_paragraphs, conversion_cta, email_capture_note, systemeio_link, playbook_module, target_ecosystem, status, priority, review_for, created_at, updated_at)`
- Both named `content_queue` but DIFFERENT columns. Never assume schema from name alone.

## SERVICE STATUS DETECTION (2026-11-05)
- `systemctl is-active svc.service` returns clean "active"/"failed" — USE this in cron.
- `systemctl status svc.service --no-pager` returns "UNKNOWN (exit=1)" even for running services in cron context — DO NOT use `status` subcommand for programmatic detection.
- `systemctl list-units --type=service --state=failed --no-pager` is reliable for finding failed services.

## SERVICE RESTART FROM CRON (2026-11-18 — CRITICAL)
- `systemctl start <svc>` ALWAYS returns "Interactive authentication required" when run from cron (no TTY for systemd auth). This is NOT a bug — it is how systemd works.
- Workaround 1 (preferred): Use `su - successbrian -c "systemctl --user start <svc>"` if the service is user-owned, or `su - root -c "systemctl start <svc>"` for system services.
- Workaround 2: Find the service's `ExecStart` directive via `systemctl cat <svc>` and run the command directly in background (nohup or &).
- Workaround 3: Ask Brian/superuser to restart in foreground session.
- NOTE: Service file names in /etc/systemd/system/ may differ from shorthand names. Always `find /etc/systemd/system/ -name '*pattern*'` first if unsure of exact name.
- NOTE: `find /home/successbrian/` times out at 10s due to snap mount traversal. Limit scope with `-maxdepth 2` or target specific subdirectories only.

## CHECK_REGISTRY SCHEMA (2026-11-05)
- `altair.altair.recheck_registry`: Uses `last_verified_at` (timestamp) for staleness checks. Does NOT have `due_date` or `updated_at` columns.
- Staleness query: `SELECT count(*) FROM altair.recheck_registry WHERE last_verified_at < NOW() - INTERVAL '30 days'`
- No `altair.recheck_registry` in ecosystem_central — only in altair DB.

## Graph Principle
- The ecosystem is a graph, NOT a tree. Never assign a system-level property (revenue, growth, traffic) to a single agent unless Brian explicitly says so. When told "A is not X," that means A focuses elsewhere — NOT that X moves to another specific agent. Revenue may flow through any path. See `ecosystem-graph-model` skill.

## Session Close
Dream → KB → second_brain → action_items → memory.
