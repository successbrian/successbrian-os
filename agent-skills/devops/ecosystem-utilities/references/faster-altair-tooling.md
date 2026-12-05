# Faster Altair One-Command Tools (verified 2026-09-15)

Four tools in `/home/successbrian/scripts/` that collapse repeated manual `psql` steps.
All connect to `ecosystem_central` (host `100.118.53.47`, user `successbrian`, auth via
`~/.pgpass` — no password arg). Each was run against the live DB and produced real output.

## 1. `sbos_intake.py` — dedup BEFORE creating a goal/initiative
Codifies the sbos-upgrade-intake rule ("investigate before creating").
```bash
python3 sbos_intake.py "proposed initiative/goal title"
```
Searches `public.initiatives` + `public.goals` for exact (`lower(title)=lower(input)`),
near (`pg_trgm similarity()`, threshold 0.6 mirrors the DB duplicate_intake_alerts guard),
and substring (ILIKE on tokens) matches. Prints a verdict:
- `DUPLICATE of <title> (id N)` — exact name/title exists
- `OVERLAPS with <title> (id N)` — near/substring match
- `NEW — no match found` — plus top-3 closest matches (with their initiative name)

**Read-only** — never inserts/updates. Run it before any new-feature intake.

## 2. `altair_preflight.sh` — one-shot SOUL startup state dump
```bash
bash altair_preflight.sh
```
Six labeled sections in one block (replaces 6 manual psql queries): (a) recent
`altair.second_brain_active` top-5, (b) `altair.recheck_registry` due today
(`last_verified_at IS NULL` OR `now()-last_verified_at >= cadence_days days`),
(c) `altair.knowledge_bridge` for altair/all in last 1h (unread first), (d)
`altair.question_engine` unanswered, (e) `altair.agent_dreams` last 24h, (f)
`altair.brian_learnings` unshared count.

## 3. `sbos_status.py` — one-command ecosystem snapshot
```bash
python3 sbos_status.py [--cron-limit N] [--cron-storage PATH]
```
Reports: active initiatives, active goals by priority (critical/high/medium/low),
unshared `brian_learnings`, recent `scratchpad` notes, registered cron jobs (reads
`~/.hermes/profiles/altair/cron/jobs.json` — 317 jobs, counts enabled/paused/error),
and top-5 critical goals by lowest `progress_pct`.

## 4. `auto_research.py` — route research notes to the work queue
```bash
python3 auto_research.py [--dry-run] [--limit N]
```
Reads `altair.scratchpad` where `category IN ('research','analyze')` AND `status='new'`,
writes a row to `successbrian_os.high_volume_work_queue`
(`task_type='research'`, `status='pending'`, `assigned_by='auto_research'`), then marks
the note `status='dispatched'` + `processed_at=now()`. Idempotent (skips already-queued
descriptions). `--dry-run` writes nothing. Actual LLM research execution is a separate
downstream worker — this only routes the notes.

## Schema / permission facts (bit me this session)
- `high_volume_work_queue` has **no `payload` column** — note content goes in `description`.
  `status` defaults to `'pending'`; `task_type` is NOT NULL (must pass).
- The table + `high_volume_work_queue_id_seq` are owned by the **`altair`** role.
  `successbrian` has full table DML but **zero `USAGE` on the sequence** → a plain INSERT
  relying on `nextval()` fails with `permission denied for sequence
  high_volume_work_queue_id_seq`. Fix (already in postgres-operational-patterns pattern #6):
  assign an explicit id — `VALUES ((SELECT coalesce(max(id),0)+1 FROM successbrian_os.high_volume_work_queue), ...)`.
- `public.initiatives`/`public.goals` ids are also NOT auto-increment (sequence out of
  sync) — same explicit-id discipline applies anywhere in this DB.

## Verification
Built an ad-hoc harness (`/tmp/hermes-verify-faster-altair.py`, since removed) that ran
each tool against the live DB: 29/29 checks passed (intake verdicts for exact/overlap/new,
all 6 preflight sections, all 6 status labels, and a full auto_research round-trip with
cleanup). Confirmed zero leftover test rows in the live DB afterward.
