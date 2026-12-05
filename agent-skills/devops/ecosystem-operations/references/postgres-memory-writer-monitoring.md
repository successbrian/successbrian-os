# Postgres memory_writer Monitoring — Diagnostic Reference

## Pattern: memory_writer Explosion

**What it looks like**: 5+ `postgres: 16/main: memory_writer` processes all at 90-100% CPU, each consuming 8-17GB RAM. Normal PostgreSQL has exactly 1 memory_writer process.

**When observed**: During heavy DML periods — enrichment pipeline queries (large `WITH candidates AS (...)` scans), mass inserts into `people_unified` tables. Seen Sep 2026 with 5+ memory_writer procs sustained for hours.

**Diagnostic commands**:
```bash
# Count memory_writer processes
ps aux | grep memory_writer | grep -v grep | wc -l

# Check CPU and memory per process
ps aux | grep memory_writer | grep -v grep | awk '{print $2, $3, $4, $11, $12, $13}'

# Check what queries are driving the load
psql -h 127.0.0.1 -p 5432 -U successbrian -d postgres -c \
  "SELECT pid, usename, state, now()-xact_start AS dur, left(query,100) AS query \
   FROM pg_stat_activity \
   WHERE datname='people_unified' AND state != 'idle' \
   ORDER BY now()-xact_start DESC LIMIT 10;"

# Check if idle-in-transaction connections are piling up
psql -h 127.0.0.1 -p 5432 -U successbrian -d postgres -c \
  "SELECT pid, state, now()-xact_start AS dur FROM pg_stat_activity \
   WHERE state = 'idle in transaction' AND now()-xact_start > interval '5 minutes';"
```

**Decision tree**:
| Scenario | Action |
|----------|--------|
| Enrichment queries running normally, memory_writer at 90%+ | **Wait** — queries will finish, memory_writer self-resolves. This is the enrichment pipeline doing its job. |
| No active enrichment queries, memory_writer still at 90%+ | **Investigate** — possible bloat or stuck transaction. Check `pg_stat_activity` for long-running queries. |
| Idle-in-transaction connections > 3 | **Cancel** the oldest: `SELECT pg_cancel_backend(<pid>);` |
| Load avg > 30, system unresponsive | **Last resort**: restart Postgres (`systemctl restart postgresql`) |

**What NOT to do**:
- Don't kill memory_writer processes directly — they're internal to Postgres and killing them can cause corruption.
- Don't assume it's a bug immediately — it's a known PostgreSQL 16 behavior under heavy DML.

**Verified**: Sep 2026 — enrichment DML drives the storm. Queries complete, memory_writer count normalizes. Ollama dual-instances at 164% CPU may compound the issue (share same host resources).
