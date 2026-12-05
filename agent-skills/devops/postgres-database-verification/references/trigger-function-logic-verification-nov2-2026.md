# Trigger Function Logic Verification — Nov 2 2026

## Error Transcript

**Symptom**: `rollup_audit.py` showed `sbostasks` trigger `trg_sbostasks_rollup_goals` enabled (tgtype=21), but goal progress_pct never updated from task state.

**Discovery queries**:
```sql
-- Trigger exists and is enabled
SELECT tgname, tgtype, tgenabled 
FROM pg_trigger 
WHERE tgrelid = 'public.sbostasks'::regclass;
-- Output: trg_sbostasks_rollup_goals | 21 | enabled

-- Trigger function exists
SELECT proname FROM pg_proc WHERE proname = 'update_goal_rollups';
-- Returns: update_goal_rollups

-- Function body is WRONG
SELECT prosrc FROM pg_proc WHERE proname = 'update_goal_rollups';
-- Returns: AVG(progress_pct) instead of done/total*100
```

**Root causes found**:
1. `AVG(progress_pct)` averages per-task progress values (0-100) — this gives wrong results when tasks are mixed (some 0%, some 50%, some 100%)
2. Trigger fires only on INSERT/UPDATE (tgtype=21), not DELETE — deleting tasks leaves goal counts stale
3. `COALESCE(NEW.goal_id, OLD.goal_id)` can be NULL if both are NULL (no-op but no error)

**Fix applied**:
```sql
CREATE OR REPLACE FUNCTION update_goal_rollups()
RETURNS trigger AS $$
DECLARE
    v_goal_id INTEGER;
    v_total INTEGER;
    v_done INTEGER;
    v_active INTEGER;
BEGIN
    v_goal_id := COALESCE(NEW.goal_id, OLD.goal_id);
    IF v_goal_id IS NULL THEN
        RETURN COALESCE(NEW, OLD);
    END IF;

    SELECT COUNT(*),
           SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END),
           SUM(CASE WHEN status IN ('active', 'pending') THEN 1 ELSE 0 END)
    INTO v_total, v_done, v_active
    FROM sbostasks
    WHERE goal_id = v_goal_id;

    v_total := COALESCE(v_total, 0);
    v_done := COALESCE(v_done, 0);
    v_active := COALESCE(v_active, 0);

    UPDATE public.goals g
    SET computed_progress_pct = CASE WHEN v_total > 0
              THEN ROUND((v_done::numeric / v_total) * 100)
              ELSE 0 END,
        progress_pct = CASE WHEN v_total > 0
              THEN ROUND((v_done::numeric / v_total) * 100)
              ELSE 0 END,
        task_count = v_total,
        active_task_count = v_active,
        updated_at = now()
    WHERE g.id = v_goal_id;

    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;
```

**Verification**:
- Smoke test: INSERT task → verify rollup → DELETE task → verify recalculation → CLEAN
- `rollup_audit.py` returned 7/7 PASS after fix

## Verification Checklist for Future Sessions

When verifying any trigger function:

1. **Check tgtype**: `21` = INSERT/UPDATE only, `29` = INSERT/UPDATE/DELETE. If the trigger should handle DELETEs but tgtype=21, it's incomplete.
2. **Inspect prosrc**: `SELECT prosrc FROM pg_proc WHERE proname = '<trigger_func>';` — look for wrong calculations, stale metrics, or missing edge cases.
3. **Smoke test**: INSERT → verify result → UPDATE → verify result → DELETE → verify result.
4. **Check COALESCE patterns**: `COALESCE(NEW.col, OLD.col)` returns NULL when both are NULL (e.g., on INSERT with no default value).

## Affected Tables/Triggers (Known)

| Trigger | Table | Function | Issue | Status |
|---------|-------|----------|-------|--------|
| trg_sbostasks_rollup_goals | sbostasks | update_goal_rollups() | AVG instead of done/total, no DELETE | FIXED Nov 2 2026 |
