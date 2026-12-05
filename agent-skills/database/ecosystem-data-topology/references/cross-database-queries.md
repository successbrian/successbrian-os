# Cross-Database Queries in PostgreSQL

PostgreSQL does **not** support cross-database references. Any query like
`ecosystem_central.public.successbrian_outbox` from the `altair` database will fail with:

```
ERROR:  cross-database references are not implemented
```

## Fix: Connect Directly

Instead of cross-database references, connect to the database that hosts the table:

```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT ... FROM public.successbrian_outbox ..."
```

## Locating a Table Across Databases

When you don't know which database hosts a table:

```sql
-- List all databases
SELECT datname FROM pg_database WHERE datname NOT IN ('postgres','template0','template1') ORDER BY 1;

-- From each database, check if the table exists
SELECT schemaname, tablename FROM pg_tables WHERE tablename = 'successbrian_outbox';
```

Run the second query against each database returned from the first until you find a match, then connect directly to that database.

## Known Multi-DB Architecture (Sep 2026)

| Table | Database | Schema |
|-------|----------|--------|
| successbrian_outbox | ecosystem_central | public |
| deal_pipeline | ecosystem_central | public |
| second_brain | altair | public |
| brian_decisions | altair | public |
| initiatives/goals | altair | public |
| knowledge_bridge | altair | public |
| agent_dreams | altair | public |

Connection string pattern:
```bash
psql -h /var/run/postgresql -U successbrian -d <database_name>
```
