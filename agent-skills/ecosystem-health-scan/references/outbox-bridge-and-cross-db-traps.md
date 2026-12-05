# Outbox Bridge & Cross-DB Query Traps

Confirmed Sep 17 2026 during :30 ecosystem health check.

## pg_to_redis_outbox_bridge

- **Process**: `pg_to_redis_outbox_bridge.py` (PID 14356, running since Sep 10)
- **Function**: Copies Postgres outbox entries to Redis `successbrian:outbox` and delivers to Brian's Telegram
- **Key insight**: `LLEN successbrian:outbox` returning 0 is NORMAL — the bridge is actively consuming. It does NOT mean messages aren't being sent.
- **Verification**: Check `ecosystem_central.public.successbrian_outbox` for recent entries with `telegram_message_id` IS NOT NULL (delivered) vs NULL (pending)

## Cross-DB Reference Trap

`ecosystem_central.public.successbrian_outbox` CANNOT be queried from `altair` via cross-DB reference. PostgreSQL returns: `ERROR: cross-database references are not implemented`

**Fix**: Connect directly to the target database:
```sql
-- WRONG (from altair DB):
SELECT COUNT(*) FROM ecosystem_central.public.successbrian_outbox;

-- CORRECT:
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM public.successbrian_outbox;"
```

This applies to ALL tables in `ecosystem_central` when queried from `altair`. The pre-flight check (`table-existence-pre-flight.md`) tells you WHICH DB has the table, but you must then connect to THAT DB directly — cross-DB references are never supported in PostgreSQL.

## Outbox Table Schema Notes

- `ecosystem_central.public.successbrian_outbox` does NOT have a `type` column — use `agent` and `created_at` for filtering
- Key columns: `agent`, `created_at`, `telegram_message_id` (delivery confirmation), `text`