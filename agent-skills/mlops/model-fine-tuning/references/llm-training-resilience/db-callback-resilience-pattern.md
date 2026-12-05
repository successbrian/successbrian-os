# DB Callback Resilience Pattern

**Implemented:** Jul 4, 2026 in `train_altair_brain.py`
**Problem:** PostgreSQL connection drops during long CPU training runs (8-80 hours), crashing training at `db_log_progress()` callback.

## Pattern

Every DB function follows this structure:

```python
_use_db = not args.no_log_to_db  # CLI flag to skip DB entirely

def _get_db():
    """Returns connection or None — never raises."""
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

def db_log_progress(step, loss, epoch, learning_rate=None):
    if _training_run_id is None or not _use_db:
        return
    conn = _get_db()
    if conn is None:
        return  # Silent skip — training continues
    try:
        cur = conn.cursor()
        cur.execute("UPDATE ... SET metrics = %s WHERE id = %s", (...))
        cur.close()
    except psycopg2.OperationalError as e:
        print(f"[DB] log_progress failed: {e}", flush=True)
        # Training continues — DB write is best-effort
```

## Key Rules

1. **`_get_db()` returns None, never raises.** Connection failure = graceful skip, not crash.
2. **Every `db_log_*` function wraps `cur.execute()` in try/except.** Catches mid-query drops.
3. **`--no_log_to_db` CLI flag** for running without any DB dependency.
4. **`_use_db` guard at top of every function** — short-circuits when DB is disabled.
5. **Best-effort, not transactional.** DB logging is observability, not mission-critical. Training correctness doesn't depend on it.
6. **Cursor lifecycle:** `cur = conn.cursor()`, use, `cur.close()` — don't leak cursors.
7. **Callback method-level protection (Jul 8, 2026):** Wrap `on_log` and `on_step_end` methods in try/except. Even with resilient `db_log_*` functions, the callback methods themselves can propagate exceptions. This prevents training crashes when DB connection dies during callback execution.

```python
class DBCallback(TrainerCallback):
    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs:
            loss = logs.get("loss")
            lr = logs.get("learning_rate")
            try:
                db_log_progress(state.global_step, loss, state.epoch, lr)
            except psycopg2.Error as e:
                print(f"[DB] on_log failed, continuing: {e}", flush=True)
            except Exception as e:
                print(f"[DB] on_log unexpected error, continuing: {e}", flush=True)

    def on_step_end(self, args, state, control, **kwargs):
        if state.global_step > 0:
            try:
                db_log_progress(state.global_step, state.log_history[-1].get("loss") if state.log_history else None, state.epoch)
            except psycopg2.Error as e:
                print(f"[DB] on_step_end failed, continuing: {e}", flush=True)
            except Exception as e:
                print(f"[DB] on_step_end unexpected error, continuing: {e}", flush=True)
```