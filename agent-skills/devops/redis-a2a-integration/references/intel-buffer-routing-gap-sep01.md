# Intel Buffer vs successbrian_outbox Routing Gap (Sep 1, 2026)

## Problem

Meghan-alpha's `intel_buffer` table (13,719 items) is **99.9% her own outputs** (13,704 from `meghan-alpha`).
DealsDesk, real-estate-lead, and other fleet agents write to `successbrian:outbox` (Redis →
`ecosystem_central.public.successbrian_outbox` PostgreSQL table), NOT to `intel_buffer`.

This means Meghan reads her own echo chamber, never seeing fleet intel from DealsDesk sweeps,
real-estate leads, or other agents — even when those agents successfully write to the outbox.

## Tables Involved

| Table | Writer(s) | Readers | Purpose |
|-------|-----------|---------|---------|
| `public.intel_buffer` | 99.9% meghan-alpha, 0.1% ai_task_queue_processor | Meghan cycles | Agent decision input |
| `public.successbrian_outbox` | All agents (via Redis → bridge) | successbrian-svc → Telegram | Brian-facing messages |
| `successbrian_os.outbox` | dealsdesk 4hr_sweep.py | pg-to-redis bridge | Separate DB outbox (different schema) |

## Diagnosis Commands

```sql
-- Check intel_buffer sources — if >99% from meghan, routing is broken
SELECT source_agent, COUNT(*) FROM intel_buffer GROUP BY source_agent;

-- Check if dealsdesk writes to intel_buffer
SELECT COUNT(*) FROM intel_buffer WHERE target_agent = 'meghan-alpha' AND source_agent = 'dealsdesk';

-- Check where dealsdesk actually writes
SELECT agent, COUNT(*), MAX(created_at) FROM successbrian_outbox WHERE agent = 'dealsdesk' GROUP BY agent;
```

## Fix Options

1. **Route fleet intel → intel_buffer**: Have DealsDesk write to `intel_buffer` with `target_agent='meghan-alpha'`
2. **Meghan reads successbrian_outbox**: Modify Meghan's cycle to poll non-Meghan messages from outbox
3. **By design**: If intentional, leave as-is and document

## Related: A2A Bridge Error

The DealsDesk→Meghan A2A `message/send` call fails with `"from and to required"` (JSON-RPC -32000),
compounding the issue. See `redis-a2a-integration/SKILL.md` pitfall entry.

## Source

Session: Sep 1, 2026 cron job. Verified via live PostgreSQL queries and system inspection.
