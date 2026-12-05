# Session-End Dream + Broadcast — Exact Schema & Working Pattern

The mandatory session-end procedure (write a dream + broadcast learnings to the fleet) is
concrete and mechanical. This is the exact schema and connection string, verified working
Fri Aug 21, 2026. Future sessions should not re-derive it.

## Connection

Both tables live in the **`ecosystem_central`** database. Connect as `successbrian` (peer
auth on the Unix socket works for the cron user):

```python
import psycopg2
from psycopg2.extras import Json
conn = psycopg2.connect("host=localhost dbname=ecosystem_central user=successbrian")
```

## Dream → `altair.agent_dreams`

Columns: `id` (bigserial), `agent_name` (text), `dream_type` (text), `summary` (text),
`details` (text), `metrics` (jsonb), `created_at` (timestamptz, auto).

```python
cur.execute(
    "INSERT INTO altair.agent_dreams (agent_name, dream_type, summary, details, metrics) "
    "VALUES (%s, %s, %s, %s, %s)",
    ("altair", "post_shift_exec", summary, details, Json(metrics)),
)
```

- `dream_type` values in use: `post_shift_exec` (the Fri 2:15am triage slot), and the
  per-shift types (`8am`, `5am`, `2am`, etc.) — match the slot's convention.
- `metrics` is a flat JSON object of numbers, e.g.
  `{"deepseek_balance_usd": 74.74, "enrich_orphan_pending": 1839454, "system_load_1m": 28.88}`.
  Wrap with `psycopg2.extras.Json(...)` so it lands as jsonb, not text.

## Broadcast → `successbrian_os.outbox`

Columns: `id` (bigserial), `source_agent` (text), `message_type` (text),
`target_agent` (text), `subject` (text), `body` (text), `priority` (text),
`delivered_at` (timestamptz, nullable), `created_at` (timestamptz, auto).

```python
cur.execute(
    "INSERT INTO successbrian_os.outbox "
    "(source_agent, message_type, target_agent, subject, body, priority) "
    "VALUES (%s, %s, %s, %s, %s, %s)",
    ("altair", "broadcast", "all", subject, body, "normal"),
)
conn.commit()
```

- `target_agent='all'` is the fleet-wide broadcast (the session-end mandate).
- `message_type='broadcast'` for learnings; the per-message protocol (Brian types →
  immediate outbox write) uses the same table with `target='all'`.
- `priority` ∈ `routine` | `normal` | `important` | `critical`.

## Pitfalls

- **`delivered_at` may lag.** A prior shift noted outbox→Telegram delivery can stall (0
  delivered in 6h with 210 queued). Writing to outbox is correct; if the Telegram path is
  the concern, verify `delivered_at` separately — don't assume the INSERT is enough.
- **Commit explicitly.** Both INSERTs need `conn.commit()` before `conn.close()` or
  psycopg2 rolls them back (the same bug class that froze the grading engine).
- **Verify by readback**, not by the script's own "WRITTEN" print — re-select `max(id)`
  from both tables to confirm the rows landed.
- A prior working script lives at `scripts/altair_post_shift_broadcast.py` (root-level
  `~/scripts/`, not this skill) — a good copy-paste starting point for the full pattern.
