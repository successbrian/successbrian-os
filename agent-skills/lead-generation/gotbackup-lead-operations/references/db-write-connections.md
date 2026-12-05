# DB Write Connections for Second Brain Tables

All `altair.*` write targets live in the **ecosystem_central** database (NOT people_unified).

## Connection Parameters

| Parameter | Value |
|-----------|-------|
| Host | 100.118.53.47 |
| Port | 5432 |
| Database | ecosystem_central |
| Schema | altair |
| Write user | successbrian |
| Password | Stored in `~/.pgpass` (do NOT hard-code) |

## Example Write Command

```bash
export PGPASSWORD='Succe55Brian!2026'
psql -h 100.118.53.47 -U successbrian -d ecosystem_central -t -A -c "INSERT INTO altair.second_brain ...;"
```

## Key Tables

| Table | Purpose | Write Method |
|-------|---------|--------------|
| `altair.second_brain` | Verified facts, lessons, learnings | SQL INSERT |
| `altair.knowledge_bridge` | Cross-agent messages | SQL INSERT (urgency: critical/important/routine) |
| `altair.agent_dreams` | Session dreams | SQL INSERT (agent_name, dream_type, summary, details, metrics, created_at) |
| `altair.brian_decisions` | Brian-locked rules | SQL INSERT (immutable once answered) |
| `altair.recheck_registry` | Items due for re-verification | SQL INSERT/UPDATE |
| `altair.question_engine` | Unanswered Brian questions | SQL INSERT |

## Critical: User Permissions

- **successbrian** (100.118.53.47:5432) — CAN write to altair schema. Use this for all writes.
- **memory_writer** (127.0.0.1:5432 or 100.118.53.47:5432) — CAN read/query people_unified, ecosystem_central but CANNOT write to altair schema. Permission denied.

## Common Mistakes

1. **Querying people_unified for altair tables** — tables like `second_brain`, `knowledge_bridge`, `agent_dreams` are NOT in people_unified. They're in ecosystem_central with altair schema.
2. **Using memory_writer for altair writes** — Permission denied. Must use successbrian.
3. **Using wrong urgency values for knowledge_bridge** — Must be `critical`, `important`, or `routine`. `high`/`medium`/`low` will fail with check constraint error.
4. **Using wrong columns for agent_dreams** — Use `agent_name`, `dream_type`, `summary`, `details`, `metrics`, `created_at`. NOT `topic`/`content`.