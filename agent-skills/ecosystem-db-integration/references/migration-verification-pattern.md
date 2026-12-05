# Migration Verification Pattern

Reusable verification script for `INSERT ... SELECT` SQL migrations in ecosystem_central.

## Usage

```bash
python3 verify_migration.py <source_table> <target_table> <sql_file>
```

## Template Script

```python
#!/usr/bin/env python3
"""Verify INSERT...SELECT migration SQL against live database."""
import psycopg2, sys

SOURCE = "public.tasks"
TARGET = "public.sbostasks"
SQL_FILE = "migration.sql"

# Columns expected in INSERT order
INSERT_COLUMNS = [
    "initiative_id", "goal_id", "project_id", "task_type", "title",
    "description", "worker_type", "assigned_to", "priority", "status",
    "next_run_at", "dependency_ids", "progress_pct", "created_at",
    "updated_at", "created_by", "source_entity_type", "source_entity_id",
    "source_ref",
]

# CASE mapping functions: source_value -> target_value or None if unmapped
def map_task_type(val):
    return {'goal': 'goal_step', 'project': 'standalone', 'task': 'goal_step'}.get(val, 'standalone')

def map_priority(val):
    if val is None: return 5
    if val == 'critical': return 1
    if val == 'high': return 3
    if val == 'medium': return 5
    if val == 'low': return 7
    if str(val).isdigit(): return int(val)
    return 5

def map_status(val):
    return {
        'pending': 'pending', 'in_progress': 'active', 'completed': 'done',
        'archived': 'done', 'resolved': 'done',
    }.get(val, 'pending')

MAPPINGS = {
    'entity_type': map_task_type,
    'priority': map_priority,
    'status': map_status,
}

def main():
    conn = psycopg2.connect(host="localhost", user="postgres", dbname="ecosystem_central")
    cur = conn.cursor()
    errors = []

    # Step 1: Column existence
    cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name='{SOURCE}' AND table_schema='public'")
    src_cols = {r[0] for r in cur.fetchall()}
    missing = [c for c in INSERT_COLUMNS if c not in src_cols]
    if missing:
        errors.append(f"Missing source columns: {missing}")
    else:
        print("✓ All source columns exist")

    # Step 2: Mapping verification
    for col, mapping_func in MAPPINGS.items():
        cur.execute(f"SELECT DISTINCT {col} FROM {SOURCE}")
        for val in [r[0] for r in cur.fetchall()]:
            result = mapping_func(val)
            if result is None:
                errors.append(f"Unmapped {col} value: {val!r}")
            else:
                print(f"  ✓ {col}: {val!r} → {result!r}")

    # Step 3: Dry-run
    with open(SQL_FILE) as f:
        sql = f.read().replace("COMMIT;", "ROLLBACK;")
    try:
        cur.execute("BEGIN;")
        cur.execute(sql)
        cur.execute("ROLLBACK;")
        print("✓ Dry-run succeeded (rolled back)")
    except Exception as e:
        errors.append(f"Dry-run failed: {e}")
        cur.execute("ROLLBACK;")

    conn.close()
    if errors:
        for e in errors:
            print(f"✗ {e}")
        sys.exit(1)
    print("✓ All verification passed")

if __name__ == '__main__':
    main()
```