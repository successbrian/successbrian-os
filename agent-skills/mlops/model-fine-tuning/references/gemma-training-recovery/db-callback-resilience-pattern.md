# DB Callback Resilience Pattern

How to make training scripts survive PostgreSQL connection drops without crashing.

## The Problem

Training crashed at step 307/709 (~43%) because the DB callback in
`on_step_end` raised `psycopg2.OperationalError: server closed the
connection unexpectedly`. No try/except, no reconnect, training dead.

This is the SAME crash that happened on Jun 29 at step 509/709. Recurring.

## The Fix (applied to train_altair_brain.py Jul 4, 2026)

Three layers of defense:

### Layer 1: _get_db() returns None on failure

```python
def _get_db():
    global _db_conn
    if not _use_db:
        return None
    if _db_conn is None or _db_conn.closed:
        try:
            _db_conn = psycopg2.connect(host=DB_HOST, user=DB_USER, dbname=DB_NAME)
            _db_conn.autocommit = True
        except psycopg2.OperationalError as e:
            print(f"[DB] Connection failed: {e}", flush=True)
            _db_conn = None
            return None
    return _db_conn
```

Key: Returns `None` instead of raising. Callers check for None.

### Layer 2: Every db_log_* checks for None connection

```python
def db_log_progress(step, loss, epoch, learning_rate=None):
    if _training_run_id is None or not _use_db:
        return
    conn = _get_db()
    if conn is None:
        return  # Silent skip — training continues
    try:
        cur = conn.cursor()
        cur.execute("UPDATE ...", (...))
        cur.close()
    except psycopg2.OperationalError as e:
        print(f"[DB] log_progress failed: {e}", flush=True)
```

All four functions follow this pattern: `db_log_start`, `db_log_progress`, `db_log_complete`, `db_log_failed`.

### Layer 3: --no_log_to_db flag

```python
parser.add_argument("--no_log_to_db", action="store_true")
_use_db = not args.no_log_to_db
```

Skip DB entirely for maximum stability. Metrics still go to stdout/log file.

## Result

Training now survives any PostgreSQL issue. DB writes are best-effort. The
training loop never touches the DB directly — all calls go through the
resilient wrappers.

## Anti-pattern (the old code)

```python
# DON'T DO THIS — crashes training on DB failure
def db_log_progress(step, loss):
    cur = _get_db().cursor()       # AttributeError if DB dead
    cur.execute("UPDATE ...", (...))  # OperationalError if connection lost
    cur.close()
```
