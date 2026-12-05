# Bytecode Recovery Technique — When .py Source Is Deleted

**Session**: 2026-09-19 (Sep 19 CDT)
**Context**: scripts/ecosystem_integration.py source was deleted. Only scripts/__pycache__/ecosystem_integration.cpython-311.pyc remained.

## Recovery Steps

### 1. Extract function signatures and SQL from .pyc
```python
import dis, marshal, types
with open('script.pyc', 'rb') as f:
    f.read(16)  # skip 16-byte header (3.7+: 16, earlier: 8)
    code = marshal.load(f)

# List all function names and their SQL strings
for const in code.co_consts:
    if isinstance(const, types.CodeType):
        print(f"FN: {const.co_name}")
        for c2 in const.co_consts:
            if isinstance(c2, str) and len(c2) > 10:
                print(f"  STR: {c2[:200]}")
```

### 2. Reconstruct table/column references from bytecode
- SQL strings embedded as constants reveal table names and column references
- Function parameter names indicate variable roles (e.g., dig_id, capture_id)
- Control flow (dis.dis()) reveals branching logic for deduplication, error handling

### 3. Cross-reference against live schema
```sql
SELECT tablename FROM pg_tables WHERE schemaname IN ('public', 'altair');
SELECT column_name FROM information_schema.columns 
WHERE table_schema='public' AND table_name='tasks';
SELECT conname, pg_get_constraintdef(oid) 
FROM pg_constraint WHERE conrelid='public.tasks'::regclass;
```

### 4. Reconstruct script, then verify before running
- Start with dry-run mode (SELECT-only queries first)
- Test each function independently
- Use BEGIN; ... ROLLBACK; for safe DML testing

## Key Failures Found During Reconstruction

1. `ecosystem.tasks` doesn't exist — actual table is `public.tasks`
2. `knowledge_bridge` column mismatch — script assumed (target, source, subject, message), actual: (source_agent, target_agent, message, urgency)
3. `worker_type` FK violation — values must come from `delegation_worker_types.worker_type`, not arbitrary strings
4. `json_each_text` for entity_id — unreliable; pass ID directly as parameter

## Tooling
- decompyle3 (Python 3.8-3.10 only — does NOT support 3.11+)
- uncompyle6 (Python 3.6-3.8)
- For 3.11+: use `marshal` + `dis` or `xdis` for cross-version analysis

## When to Use
- Script deleted but `.pyc` exists in __pycache__/
- Need to understand what a script does without running it
- Integration debugging when original code is lost
