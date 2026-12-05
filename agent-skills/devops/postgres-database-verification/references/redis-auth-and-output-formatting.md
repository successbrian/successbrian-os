# Redis Auth & psql Output Formatting — Best Practices

## Redis Auth (avoid -a flag in scripts)

The `-a` flag shows the password in process listings. For scripts and automation, use the env var instead:

```bash
# Preferred — password not visible in ps/top:
REDIS_PASSWORD='RedisA2A2026SecurePass' redis-cli LLEN "successbrian:outbox"
REDIS_PASSWORD='RedisA2A2026SecurePass' redis-cli LRANGE "successbrian:outbox" 0 -1
REDIS_PASSWORD='RedisA2A2026SecurePass' redis-cli PING

# Interactive use -a flag is OK (or use --no-auth-warning to suppress warning):
redis-cli -a 'RedisA2A2026SecurePass' --no-auth-warning PING
```

## psql Output for Automation

Three formats, use the right one:

| Format | Command | Use Case |
|--------|---------|----------|
| Raw aligned | `psql -t -c "query"` | Human reading — messy for parsing |
| Unaligned tab | `psql -tA -F '\t' -c "query"` | Tab-separated — CRASHES on embedded tabs/newlines in data |
| **CSV** | `psql --csv -t -c "query"` | **Best for scripting** — Python `csv` module handles embedded newlines/tabs/commas |

**Critical**: `psql -tA -F '\t'` (unaligned tab) does NOT quote embedded newlines/tabs. If scraped data contains a tab or newline, columns shift and parsing crashes with `ValueError: could not convert string to float: ' PG183'`. **Always use `--csv -t` when piping psql output to Python.**

```python
import csv, io, subprocess

def run_psql(query, db='ecosystem_central'):
    cmd = ['psql', '-h', '127.0.0.1', '-U', 'successbrian', '-d', db,
           '--csv', '-t', '-c', query]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        print(f"PSQL error: {result.stderr}")
        return []
    reader = csv.reader(io.StringIO(result.stdout))
    return [row for row in reader if row]
```
