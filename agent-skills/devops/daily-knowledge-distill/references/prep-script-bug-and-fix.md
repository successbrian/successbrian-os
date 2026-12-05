# Prep Script Bug & Fix — `int('')` crash (2026-08-10)

## Symptom

At 9pm CDT the prep phase (`daily_distill_prep.py`) crashed, so the 9:30pm distill session found:
- Empty `altair.distill_queue` for `CURRENT_DATE`
- No digest file at `/home/agents/workspace/distill-digest/$(date +%F).md`
- A backlog of unprocessed rows from the previous day (08-07, 4 agents, `rewrite_status='pending'`)

## Root Cause

The script shells out to psql with `-tA` (tuples-only, unaligned) and parses output by splitting on `|`:

```python
parts = [p.strip() for p in line.split("|")]
dreams[parts[0]] = {"count": parts[1], ...}   # parts[1] can be "" when SQL returns empty/NULL
...
dcount = int(dream_info["count"])              # ValueError: invalid literal for int() with base 10: ''
```

Empty count strings come from agents whose dream-count aggregation returned blank (e.g. summary text leaked into the agent-name column of the dreams query, producing rows with empty counts). Three more `int(d.get('count', 0))` / `int(d["count"])` call sites crashed later in digest writing.

## The Fix (safe-int pattern — reusable anywhere psql output is parsed)

```python
def _safe_int(v):
    try:
        return int(str(v).strip() or 0)
    except ValueError:
        return 0

dcount = _safe_int(dream_info["count"])
```

Also fix digest-writing expressions:
```python
sum(int(d.get('count') or 0) for d in dreams.values())   # was int(d.get('count', 0))
int(d["count"] or 0)                                       # was int(d["count"])
```

## General Rule

**Any script that parses `psql -tA` output must safe-int every numeric column.** SQL returns empty strings for NULL/empty, and CSV-style parsing on `|` loses type info. Apply `_safe_int` (or `int(x or 0)`) at every boundary — don't wait for the crash.

## End-to-End Recovery (what worked)

1. Patch the crash sites (3 locations found via `search_files` for `int\(.*count`).
2. Re-run `python3 daily_distill_prep.py` — it flushes + regenerates today's queue. Two crashes surfaced sequentially (line 146, then line 242); fix iteratively until "DISTILL PREP COMPLETE".
3. Verify prep output: digest file written, hotdir daily-distill file written, KB notification sent.
4. Proceed with the normal distill workflow (rewrites, knowledge inserts, summary, queue update, meghan bridge).

## Verification Evidence Pattern

Ad-hoc verify script (tempfile under /tmp with `hermes-verify-` prefix):
- Source-level: patch markers present in file
- Semantics: `_safe_int('')`, `_safe_int(None)`, `_safe_int('abc')` → 0; `'84'` → 84
- `py_compile` clean
- SQL file syntax: `BEGIN; \i file; ROLLBACK;` with `ON_ERROR_STOP=1` (no mutation)
- Committed state: row counts, exact titles, queue statuses (`done`/`skipped`), bridge row count
- Artifacts: SOUL sizes, digest mtime, hotdir summary size

Gotcha found while verifying: `title LIKE 'Daily Distill Complete%'` matched an OLD legitimate run from 07-13 (same prefix, different date). Match the exact dated title, not a prefix.
