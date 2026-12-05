# Outbox Agent Name Mapping — Two-Table Reality (Sep 18 2026)

**Discovered during :30 ecosystem analysis cron session.** Two outbox tables exist in `ecosystem_central` with different column names and agent name formats. Confusing them wastes 3+ round-trips.

## `ecosystem_central.public.successbrian_outbox`

- **Agent column**: `agent` (NOT `source_agent`)
- **Agent name format**: NON-hyphenated — `meghan`, `dealsdesk`, `altair`
- **Query example**: `SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='meghan' AND created_at >= NOW() - INTERVAL '24 hours';`
- **Verified**: `agent='meghan'` returns 8 results, `agent='meghan-alpha'` returns 0

## `ecosystem_central.successbrian_os.outbox`

- **Agent column**: `source_agent` (NOT `agent`)
- **Agent name format**: Hyphenated — `meghan-alpha`, `dealsdesk`, `altair`
- **Query example**: `SELECT COUNT(*) FROM successbrian_os.outbox WHERE source_agent='meghan-alpha';`
- **Queries for `agent='meghan'` on THIS table return zero** — wrong column name AND wrong name format

## Key Takeaway

When querying outbox data for :30 checks or agent activity:
1. **Check which table you need** — `public.successbrian_outbox` for operational messages, `successbrian_os.outbox` for workflow pipeline tracking
2. **Match the column name to the table** — `agent` for public, `source_agent` for successbrian_os
3. **Match the name format** — non-hyphenated for public, hyphenated for successbrian_os

## Common Mistake

The SBOS ecosystem uses both tables simultaneously. A query for `WHERE agent='meghan'` works on `public.successbrian_outbox` but fails on `successbrian_os.outbox` (which needs `WHERE source_agent='meghan-alpha'`). The error "zero results" doesn't mean the agent is inactive — it means you hit the wrong table-column combination.
