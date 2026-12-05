# Replace Cron Polling with PostgreSQL LISTEN/NOTIFY Push

## When to use
A cron job polls a table for "urgent" rows (e.g. `priority='now'` tasks) on a fixed interval. Two friction points: (1) urgency is defeated by waiting for the next window, (2) the poll query scans a growing table (CPU/table-scan cost). Replace the poll with a DB-driven push.

## Architecture (3 pieces, all natively in PostgreSQL — no new external deps)

1. **Partial index** so the "unnotified" query never scans the full table:
   ```sql
   CREATE INDEX CONCURRENTLY idx_action_items_unnotified
     ON public.action_items (priority) WHERE notified_at IS NULL;
   ```
   `CONCURRENTLY` avoids blocking writes on a live table.

2. **Trigger + `pg_notify`** — fires the instant a matching row is INSERTed/UPDATEed:
   ```sql
   CREATE OR REPLACE FUNCTION notify_urgent_action() RETURNS TRIGGER AS $$
   BEGIN
       IF NEW.priority = 'now' AND NEW.notified_at IS NULL THEN
           PERFORM pg_notify('urgent_action_channel', row_to_json(NEW)::text);
       END IF;
       RETURN NEW;
   END;
   $$ LANGUAGE plpgsql;

   CREATE TRIGGER urgent_action_trigger
     AFTER INSERT OR UPDATE ON public.action_items
     FOR EACH ROW EXECUTE FUNCTION notify_urgent_action();
   ```

3. **Python listener daemon** — `LISTEN` on the channel, fire the notification script, mark the row notified to prevent duplicate alerts:
   ```python
   conn = psycopg2.connect(dbname=..., user=..., host="/var/run/postgresql")
   conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_AUTOCOMMIT)
   cur = conn.cursor()
   cur.execute("LISTEN urgent_action_channel;")
   while True:
       if select.select([conn], [], [], 5) != ([], [], []):
           conn.poll()
           while conn.notifies:
               task = json.loads(conn.notifies.pop(0).payload)
               subprocess.run(["/path/to/send_script.py", formatted_message])
               cur.execute("UPDATE public.action_items SET notified_at=NOW() WHERE id=%s", (task["id"],))
   ```
   Wrap as a `systemd` unit with `Restart=on-failure` and `After=postgresql.service`.

## Key pitfalls (learned Aug 21 2026)

- **Verify the column names exist before writing the trigger.** The `sbos-routing` skill's cron query referenced `assigned_to`, but the live `public.action_items` table has NO `assigned_to` column (it was dropped in a prior fix). `CREATE INDEX ... (assigned_to, ...)` failed. Check with `SELECT column_name FROM information_schema.columns WHERE table_name='action_items';` first. Only `priority`, `worker_type`, `status`, `notified_at` existed.
- **Mark `notified_at` inside the listener** (not in the trigger) — this is what prevents the old cron job (if left running as a safety net) from double-alerting.
- **Autocommit is mandatory** — `LISTEN`/`NOTIFY` only works outside an explicit transaction block. Use `ISOLATION_LEVEL_AUTOCOMMIT`.
- **Test end-to-end with a throwaway row** — `INSERT ... RETURNING id`, then `journalctl -u <listener>.service -f` should show the send script firing within a second.
- **Keep the old cron as a safety net** during the transition — the listener's `notified_at` update makes it idempotent (the cron sees `notified_at IS NULL` = false and skips), so both can coexist until confidence is built, then retire the cron.

## Verification checklist
- [ ] `\d public.action_items` shows the partial index
- [ ] `INSERT` a `priority='now'` test row → listener log shows send fired in <1s
- [ ] `SELECT notified_at FROM ... WHERE id=<test>` is non-NULL afterward
- [ ] `systemctl status <listener>.service` = active, `Restart=on-failure`
- [ ] Old cron (if still enabled) does NOT send a second alert for the same row
