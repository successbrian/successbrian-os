# Remote Task Reporter Implementation (Foxtrot4)

Pattern for running `task_reporter.py` on a remote machine that connects to K11's PostgreSQL via Tailscale.

## Requirements

- Remote machine on the same Tailscale network as K11-Alpha (100.118.53.47)
- `psycopg2` installed (psql NOT required, but recommended for debugging)
- TCP access to K11 on port 5432 via Tailscale IP

## PostgreSQL Server Setup (K11 side)

1. **listen_addresses** must include K11's Tailscale IP:
   ```ini
   listen_addresses = 'localhost,100.118.53.47'
   ```
2. **Restart PostgreSQL** after changing listen_addresses:
   ```bash
   sudo systemctl restart postgresql
   ```
3. **pg_hba.conf** must trust the remote machine's Tailscale IP:
   ```
   host people_unified successbrian <remote-tailscale-ip>/32 trust
   ```

## Task Reporter (Remote Edition)

On remote machines without psql, use the psycopg2-based version:

```python
import psycopg2, json, socket

DB_HOST = "100.118.53.47"
DB_NAME = "people_unified"
DB_USER = "successbrian"

def report(agent_name, task_type, status="complete", items_found=0,
           items_processed=0, errors=0, duration_seconds=None,
           result=None, source="script", node=None):
    
    if node is None:
        node = socket.gethostname()
    
    payload = {
        "agent": agent_name, "task": task_type, "status": status,
        "completed": items_processed, "items_found": items_found,
        "errored": errors, "duration_seconds": duration_seconds or 0,
        "node": node, **(result or {})
    }
    
    try:
        conn = psycopg2.connect(host=DB_HOST, user=DB_USER, dbname=DB_NAME)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO public.scrape_logs (node, level, event, payload, source)
            VALUES (%s, 'normal', %s, %s::jsonb, %s)
        """, (node, f"{agent_name}:{task_type}", json.dumps(payload), source))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[task_reporter] ERROR: {e}", file=sys.stderr, flush=True)
```

## Verifying Connectivity

```bash
# From the remote machine
psql -h 100.118.53.47 -U successbrian -d people_unified -c "SELECT 1 as test"
# Should return: 1
```

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| "Connection refused" on port 5432 | PostgreSQL not listening on Tailscale IP | Check listen_addresses, restart PG |
| "No pg_hba.conf entry" | Remote IP not trusted | Add `host people_unified successbrian <IP>/32 trust` to pg_hba.conf, reload |
| "Role successbrian does not exist" | Wrong user | Use postgres superuser or correct role |
