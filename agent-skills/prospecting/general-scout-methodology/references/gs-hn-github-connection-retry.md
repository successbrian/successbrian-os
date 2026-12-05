# HN+GitHub Script DB Connection Retry Pattern

## Problem
Long-running HN+GitHub scout scripts (e.g. `gs_showhn_github_sep20.py`) crash mid-run when DB connections drop. The initial run on Sep 19 hit: `psycopg2.OperationalError: SSL connection has been closed unexpectedly` during `insert_lead_batch`. Result: entire run lost — 130 stories processed, 0 leads committed.

## Fix Applied
Both `get_connection()` and `insert_lead_batch()` now have retry logic:

### get_connection() — 3x retry with 3s backoff
```python
def get_connection():
    for attempt in range(3):
        try:
            conn = psycopg2.connect(
                host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
                user=DB_USER, password=DB_PASS, connect_timeout=15,
            )
            return conn
        except (psycopg2.OperationalError, OSError) as e:
            print(f"  [DB conn retry {attempt+1}/3] {e}")
            time.sleep(3)
    raise RuntimeError("Failed to connect to DB after 3 attempts")
```

### insert_lead_batch() — 3x retry with reconnect + 5s backoff
```python
def insert_lead_batch(conn, leads):
    if not leads: return 0
    for attempt in range(3):
        try:
            cur = conn.cursor()
            staging = [(name, email, SOURCE, url) for name, email, url in leads]
            cur.execute("CREATE TEMP TABLE IF NOT EXISTS _gs_staging (...)")
            cur.execute("TRUNCATE _gs_staging")
            cur.executemany("INSERT INTO _gs_staging VALUES (%s,%s,%s,%s)", staging)
            cur.execute("INSERT INTO lead_scraper.oliabo_leads ... WHERE NOT EXISTS ...")
            n = cur.rowcount; conn.commit(); cur.close()
            return n
        except (psycopg2.OperationalError, OSError) as e:
            print(f"  [insert retry {attempt+1}/3] {e}")
            try: conn.close()
            except: pass
            time.sleep(5)
            conn = get_connection()
    return 0
```

## Also Applied
- flush=True on all print() calls in main loop for live log visibility during long runs (Python buffers stdout when not writing to a TTY).

## Verification
Run: `python3 -c "import ast; ast.parse(open('script.py').read()); print('OK')"` before each run. Live test: completed run after patch inserted 27 leads successfully.

## Applicability
Any script with a long-running loop + persistent DB connection should use this pattern.
