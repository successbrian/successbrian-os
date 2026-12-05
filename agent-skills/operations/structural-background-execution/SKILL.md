---
name: structural-background-execution
description: Build always-on background workers; keep the front snappy.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Structural Background Execution

Brian's hard-coded operating model (Sep 16 2026): the conversational agent (Altair) is a THIN,
snappy front — receive, store, reply ≤3 lines — while ALL real thinking and work runs in the
background as hard mechanisms. His words: "a SOUL.md isn't strong enough" — do not rely on the
agent's prompt discipline; build cron workers, queues, and one-line helpers that run regardless of
any session.

## Principle

- Front = snappy. Every message: ingest → store → ≤3-line reply. No long inline investigation.
- Background = deep. All real work (deep thinking, research, builds) is fired into background
  mechanisms; only the FULLY-REFINED final result ever reaches the user — never intermediate
  thinking, never a half-answer. Deep think DEEPER, not less — just out of the user's sight.
- Structure > prompt. To make the ecosystem reliably do X, make X a cron/worker/helper, not a line
  in SOUL.md the agent might forget.

## The hard-coded helpers (built + wired, under /home/agents/workspace/scripts/)

- `sbos_enqueue.py` — add a work item to the queue in one line; drained by `sbos_worker.py` (every 2 min).
- `sbos_worker.py` — drain the work queue via `FOR UPDATE SKIP LOCKED`; one-shot or `--loop`.
- `deep_think.py` — enqueue a topic for background deep thinking (`--add`/`--show`/`--complete`/`--get`);
  drained by the deep-think-worker cron (every 10 min) which writes ONE refined result back to
  `altair.deep_think_queue`.
- `knowledge_lookup.py` — consult ALL sources in one shot (Postgres → AnythingLLM → .md → SearXNG →
  web), source-tagged, sub-5s, fail-graceful per source.
- `sbos_snapshot.py` — "what's happening now" rollup into `altair.state_snapshot` (every 10 min).
- `user_log.py` — record important user statements in a rolling 14-day window (`altair.user_daily_log`);
  a rolloff cron archives >14d to JSONL at 3am daily.

Symlink each into `~/.hermes/scripts/` — the cron `script` field only accepts a bare filename and
rejects absolute/home-relative paths.

## Wiring a NEW background mechanism (repeatable pattern)

1. Decide the trigger: on-demand helper vs periodic cron vs always-draining worker.
2. Write the helper CLI (`--add`/`--show`/`--complete` style; fail-graceful per source; never fabricate).
3. `ln -sf` it into `~/.hermes/scripts/`.
4. Register the cron: `no_agent=true` for pure-script jobs, `script=<bare filename>`, `deliver=local`.
5. If the script needs args, wrap it in a `*.sh` that calls it with args, and point the cron at the wrapper.

## Pitfalls

- The cron `script` field requires a BARE filename under `~/.hermes/scripts/` — absolute paths are rejected.
- `no_agent=true` cron: empty stdout = silent (watchdog pattern); non-zero exit = error alert. Design
  scripts to stay quiet when there is nothing to report.
- Queue drains must be idempotent: claim with `SELECT ... FOR UPDATE SKIP LOCKED` so concurrent cron
  ticks do not double-run the same item.
- Deep thinking is bounded by the MODEL, not the mechanism — route deep background jobs to a capable
  model (Sonic / qwen-a3b), not the free kilo-auto models meant for mechanical/repetitive work.
- Verify every new helper against the live DB schema first (`information_schema.columns`); do not
  assume column names. The `altair` role has DDL on ecosystem_central.
- **CRITICAL: execute_code tool is BLOCKED in cron jobs** — cron jobs run without a user present,
  and `execute_code` (arbitrary Python via subprocess) is blocked by `approvals.cron_mode`. All DB
  queries, system checks, and pipeline ops must use the `terminal` tool with plain shell commands
  instead. Scripts that call `execute_code` fail with BLOCKED; convert to `terminal()`/`psql`/
  `curl`/`redis-cli` calls. (Learned from ecosystem-health-check cron job, Sep 17 2026.)
- **DB database context matters**: Tables like `successbrian_outbox` live in the `ecosystem_central`
  database, NOT `altair`. Connect with `psql -d ecosystem_central` then use `public.*` prefix.
  Cross-database three-part naming (`ecosystem_central.public.table`) is NOT supported by PostgreSQL —
  you must be IN the database that contains the table. See `second-brain` skill for the `public.*`
  schema rule.
