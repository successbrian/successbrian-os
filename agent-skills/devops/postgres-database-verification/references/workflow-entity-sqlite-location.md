# workflow_entity is in Node Zero's n8n SQLite, NOT Postgres

## Symptom

A health check or tracker queries `workflow_entity` from `ecosystem_central` via psql/psycopg2 and gets:

```
psycopg2.errors.UndefinedTable: relation "workflow_entity" does not exist
LINE 8: (SELECT active FROM workflow_entity WHERE name = ...
```

The table exists — but not in Postgres.

## Root Cause

n8n on Node Zero (`srv1485029`, `100.118.196.66`) is a bare-metal systemd service using **SQLite** at `/root/.n8n/database.sqlite`. The `workflow_entity`, `workflow_history`, `shared_workflow`, and `user_api_keys` tables live there. They are **not** in any Postgres database. `ecosystem_central` has no knowledge of them.

## Fix

Query n8n state via its SQLite DB or REST API, never via Postgres:

```bash
# SQLite query
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT id, name, active FROM workflow_entity LIMIT 5;"'

# REST API (with X-N8N-API-KEY header)
curl -s http://100.118.196.66:5678/api/v1/workflows -H "X-N8N-API-KEY: <key>"
```

## When This Bites

- Phase 3 trackers or monitors that check n8n workflow status from Postgres
- Any script that assumes `workflow_entity` is queryable from `ecosystem_central`
- Cross-database alert correlation: an alert fires in `ecosystem_central` but the actual state lives in a different database (this is the same class as the `cross-db-alert-correlation` pitfall)

## Verification

```bash
# Confirm the table does NOT exist in ecosystem_central
PGPASSWORD=your-password-here psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "\dt workflow_entity"
# Expected: No rows returned

# Confirm it DOES exist in Node Zero SQLite
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite ".tables workflow_entity"'
# Expected: workflow_entity
```