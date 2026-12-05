# psql Cron Connection Patterns (Sep 17, 2026)

## When to use

Running psql queries from cron mode or scheduled jobs where `execute_code` is blocked.

## Blocked Tools in Cron Mode

| Tool | Status |
|------|--------|
| `execute_code` | **BLOCKED** — no Python subprocess calls of any kind |
| `python3 -c` inline | **BLOCKED** — lifecycle guard |
| `curl | python3` pipe | **BLOCKED** — tirith:curl_pipe_shell |
| `nohup`, `disown`, `setsid`, `&` | **BLOCKED** |
| `sudo` | **BLOCKED** — approval-gated, hangs |
| `write_file` | ✅ OK |
| `terminal()` | ✅ OK |
| `skill_view` | ✅ OK |

## Working psql Patterns

### TCP Path (fleet default — use for scripts)
```bash
PGPASSFILE=~/.pgpass PGPASSWORD='...' psql -h <host> -U <user> -d <db> -t -A -c "SQL"
```

### Socket Path (debug only — peer auth)
```bash
psql -h /var/run/postgresql -U successbrian -d <db> -t -A -c "SQL"
```

### SQLite
```bash
sqlite3 <db>
```

## Redis Outbox Verification Pattern

**Critical**: `LLEN` on the Redis queue can show 0 even when messages were written, because the daemon delivers instantly. Always verify via Postgres:

```bash
psql -d ecosystem_central -tAc "SELECT id, agent, priority, telegram_message_id FROM public.successbrian_outbox ORDER BY id DESC LIMIT 5"
```

If `telegram_message_id` is set, the message was delivered to Telegram.

## Cross-Database Trap

`ecosystem_central.public.successbrian_outbox` **cannot** be queried from the `altair` database:

```bash
# WRONG — fails with "cross-database references are not implemented"
psql -d altair -c "SELECT COUNT(*) FROM ecosystem_central.public.successbrian_outbox"

# CORRECT — connect to the target database first
psql -d ecosystem_central -c "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='dealsdesk'"
```