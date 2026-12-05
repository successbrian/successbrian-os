# SBOS Capture → Delegate Tooling (Sept 15, 2026)

Hard-coded tooling for the "fast capture → background delegate → snappy reply" loop.

## Components

- `altair.scratchpad` (PostgreSQL, host 100.118.53.47, db ecosystem_central, user
  successbrian via ~/.pgpass) — fast idea/note capture. Columns: id serial, content,
  category, status (new/processing/dispatched), created_at, processed_at, note jsonb.
  Indexed on status.

- `/home/successbrian/scripts/sbos_note.py "idea text" [--category X]`
  One-command note capture. Inserts into altair.scratchpad AND echoes to
  altair.second_brain. Prints a one-line confirmation (id + status). Use this instead of
  hand-writing SQL INSERTs for idea/goal capture — it's the fast path.

- `/home/successbrian/scripts/sbos_dispatcher.py`
  Reads scratchpad where status='new', marks them 'dispatched', and writes each into
  `successbrian_os.high_volume_work_queue` as a research/pending task (payload = note
  content). Runs via cron `sbos-dispatcher` (no_agent, every 15 min, script at
  ~/.hermes/scripts/sbos_dispatcher.py).

## Quirk / gotcha

- successbrian lacks USAGE on the high_volume_work_queue id sequence, so the dispatcher
  assigns id explicitly via `COALESCE(MAX(id),0)+1` with a savepoint retry on
  unique-violation. Do not rely on the sequence.
- The cron `script=` param must be a bare filename relative to ~/.hermes/scripts/, not an
  absolute path — copy the script there first.

## Workflow

1. `sbos_note.py "the idea"` (instant)
2. dispatcher cron (≤15 min later) routes it to the work queue
3. a background worker picks it up from the queue and does the research/coding/strategy
4. Altair stays in the TUI, snappy, the whole time
