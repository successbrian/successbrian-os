# grade_infra_local.py — Connection Fixes (Aug 10, 2026)

Two connection bugs were discovered and fixed in the infra grading script.

## Bug 1: DB_CONFIG Used Unix Socket Instead of TCP

**Symptom:** Script connected to wrong PostgreSQL instance, query returned 0 pending items even when grading_queue had items to process.

**Root cause:** `DB_CONFIG = {'host': 'localhost', 'user': 'successbrian', ...}` — `host='localhost'` in psycopg2 resolves to a Unix socket connection. The `successbrian` user via Unix socket saw a different database view than the `postgres` user via TCP (`127.0.0.1:5432`).

**Fix:**
```python
# BEFORE (wrong — Unix socket, wrong PG instance)
DB_CONFIG = {'host': 'localhost', 'user': 'successbrian', 'database': 'ecosystem_central'}

# AFTER (correct — TCP, postgres user, trust auth)
DB_CONFIG = {'host': '127.0.0.1', 'user': 'postgres', 'database': 'ecosystem_central'}
```

**Verification:**
```bash
python3 -c "
import psycopg2
conn = psycopg2.connect(host='127.0.0.1', user='postgres', database='ecosystem_central')
cur = conn.cursor()
cur.execute(\"SELECT COUNT(*) FROM grading_queue WHERE status = 'pending'\")
print(f'Pending: {cur.fetchone()[0]}')
conn.close()
"
```

## Bug 2: SearXNG Port 8888 → 8889

**Symptom:** `searxng_search()` received "OK" text response instead of JSON. The market price lookup silently failed, causing all items to use the `float(price) * 1.4` fallback.

**Root cause:** Port 8888 is occupied by a Node.js process that returns "OK" to all requests. The actual SearXNG instance (pid 49732, running since Jun 29) listens on port **8889**.

**Fix:**
```python
# BEFORE (wrong)
url = f"http://127.0.0.1:8888/search?q={q}&format=json"

# AFTER (correct)
url = f"http://127.0.0.1:8889/search?q={q}&format=json"
```

**Port discovery pattern:**
```bash
# Find the actual SearXNG port
sudo lsof -i -P -n 2>/dev/null | grep searx | grep LISTEN
# or
sudo ss -tlnp | grep searx
# Verify it returns JSON
curl -s "http://127.0.0.1:<PORT>/search?q=test&format=json" | python3 -c "import sys,json; d=json.load(sys.stdin); print(len(d.get('results',[])))"
```

**⚠️ Do NOT assume SearXNG is on 8888.** Always verify the port before hardcoding it in scripts. The port could change if SearXNG is restarted with different config.
