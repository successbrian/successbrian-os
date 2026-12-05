# Weekly On-Demand Bus Report Self-Test Procedure

This document captures the verified procedure for the weekly self-test cron job that validates the `/busreport` on-demand feature end-to-end.

## Verification Steps (All Must Pass)

1. **Script Execution** — Run `python3 /home/successbrian/.hermes/scripts/bus_report.py`
   - Must exit with code 0
   - Stdout must contain "Bus Report"

2. **daily_brief_news Insert** — Verify row in `public.daily_brief_news`
   - `category = 'bus_report'`
   - Most recent row (`ORDER BY created_at DESC LIMIT 1`)

3. **ref_tags Insert** — Verify row in `public.ref_tags`
   - `agent = 'altair'`
   - `topic = 'bus_report'`
   - Most recent row

4. **Telegram Bot Token** — Verify `.env` token resolves to `@altairaltair_bot`
   - API call: `curl https://api.telegram.org/bot<TOKEN>/getMe`
   - Response `result.username` must equal `altairaltair_bot`

5. **on_demand_bus_report_invocation Insert** — Log test invocation
   - Table location: `ecosystem_central.public.on_demand_bus_report_invocation`
   - Schema (verified 2026-09-06):
     ```text
     id                    bigint (PK, auto)
     invoked_at            timestamptz NOT NULL DEFAULT now()
     platform              text NOT NULL
     chat_id               text
     user_id               text
     trigger_text          text
     script_exit_code      integer
     script_stdout         text
     script_stderr         text
     response_sent         boolean DEFAULT false
     telegram_send_ok      boolean
     telegram_error        text
     execution_ms          integer
     created_at            timestamptz NOT NULL DEFAULT now()
     ```
   - **Permission fix**: `successbrian` needs `USAGE` and `SELECT` on the backing sequence:
     ```sql
     GRANT USAGE, SELECT ON SEQUENCE on_demand_bus_report_invocation_id_seq TO successbrian;
     ```
     After the grant, the self-test can insert with `successbrian` without `postgres` superuser access.

6. **knowledge_bridge Push** — Push results to `altair` and `meghan`
   - Table location: `ecosystem_central.public.knowledge_bridge`
   - Columns: `source_agent`, `target_agent`, `message`, `urgency`
   - `category = 'selftest'` is encoded in the message text because this table has no `category` column
   - `urgency = 'low'` (all pass) or `'high'` (any fail)

## Test Invocation Insert (Reference)

```sql
INSERT INTO public.on_demand_bus_report_invocation
  (platform, trigger_text, script_exit_code, script_stdout, script_stderr,
   response_sent, telegram_send_ok, telegram_error, execution_ms)
VALUES
  ('selftest', '/busreport (weekly selftest)', 0, 'Bus Report @ ...', '',
   false, false, '', 4217);
```

## Knowledge Bridge Insert (Reference)

```sql
INSERT INTO public.knowledge_bridge
  (source_agent, target_agent, message, urgency)
VALUES
  ('altair', 'altair', 'Weekly on-demand bus report self-test PASSED. category=selftest. <details>', 'low'),
  ('altair', 'meghan', 'Weekly on-demand bus report self-test PASSED. category=selftest. <details>', 'low');
```

## Related Skills

- `on-demand-bus-report` — Multi-platform handler for `/busreport` command
- `postgres-database-verification` — Verify live schema and sequence permissions before writing
