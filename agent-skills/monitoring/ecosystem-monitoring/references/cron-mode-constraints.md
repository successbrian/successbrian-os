# Cron Mode Constraints (2026-09-17)

When running as a scheduled cron job (no user present):

1. **`execute_code` is BLOCKED** — runs arbitrary Python that bypasses shell-string approval checks. Cron jobs MUST use `terminal` directly for ALL shell/database/Redis work.

2. **Redis module available in default python3** — `python3 -c "import redis"` works without venv. Use `redis-cli` for queue ops; verify writes with `LLEN` immediately after `LPUSH`.

3. **Verify Redis writes via Postgres outbox** — `LLEN` may show 0 because the successbrian-svc daemon delivers instantly. Check `SELECT id, agent, priority, telegram_message_id FROM ecosystem_central.public.successbrian_outbox ORDER BY id DESC LIMIT 5` as ground truth.

4. **Security scanner blocks emoji in terminal commands** — avoid Unicode variation selectors in `python3 -c` strings passed to terminal. Use plain ASCII only.

5. **Meghan agent naming** — active agent is `meghan-alpha` (457 msgs/24h). Old `meghan` dormant since 06:30. Do not query `agent='meghan'` expecting recent activity.

6. **Cross-database queries fail** — `ecosystem_central.public.successbrian_outbox` cannot be queried from `altair` DB. Connect directly to `ecosystem_central` for outbox/dealsdesk tables.

7. **AnythingLLM API on :3000, not :3001** — `curl http://127.0.0.1:3000/api/health` returns 200. :3001 is not the API port.

8. **`successbrian_outbox` schema** — columns are `id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at`. No `status` column, no `payload` column. Delivery verified by `telegram_message_id IS NOT NULL`.