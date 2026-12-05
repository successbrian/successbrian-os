# Redis CLI Password Pattern (Verified Sep 17 2026)

## Problem
`redis-cli -h 127.0.0.1 -a "$REDIS_PW"` fails with `WRONGPASS` when env var is used.
The env var expansion does not work in the cron shell context.

## Working Pattern
```bash
redis-cli -h 127.0.0.1 -a 'RedisA2A2026SecurePass' --no-auth-warning LLEN successbrian:outbox
```
Always use inline literal password with single quotes.

## Redis Push Pattern (cron-safe)
Do NOT use `redis-cli LPUSH` with inline JSON containing double quotes — bash quoting fails.
Instead, write a Python script and execute it via terminal:
1. Write script via `write_file` (no shell escaping issues)
2. Execute: `python3 /path/to/script.py`
3. Confirm via `redis-cli ... LRANGE key 0 N`
4. Pop duplicates if verification re-pushed: `redis-cli ... RPOP key` (repeat N times)
