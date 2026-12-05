# Outbox Query Patterns

## Large result sets
The outbox grows continuously. When querying for pending messages:
- Use `-t -A -F'|'` for scriptable, no-header output
- Redirect to `/tmp/outbox_pending.tsv` for files >50KB
- Page through with `read_file` instead of re-running queries
- Full output is saved automatically to `~/.hermes/profiles/altair/cache/terminal-output/` when truncated

## Schema verification
When queries fail with "column does not exist":
- Run `\d table_name` before retrying
- Outbox uses `source_agent`, not `agent`
- agent_dreams (in altair DB): uses `agent` + `category` + `created_at` columns; NO `agent_name` or `dream_type` columns. Columns: id, agent, category, training_topic, title, content, key_findings (jsonb), metadata (jsonb), created_at
- logs uses `log_level`, not `level`; `logs_summary` does not exist — aggregate `logs` with `GROUP BY source_agent, log_level`

## DB authentication
- `psql -U altair -h 100.118.53.47` fails with peer auth
- Use `sudo -u postgres psql -d ecosystem_central` (local socket) or `psql -U successbrian -h 100.118.53.47 -d ecosystem_central` with `.pgpass`
- Never set `PGPASSWORD` — it overrides `.pgpass` and causes auth failures

## Race-condition pattern
After bulk outbox UPDATE, new rows may arrive during the sweep window. Always re-check:
```sql
SELECT COUNT(*) FROM successbrian_os.outbox WHERE delivered_at IS NULL;
```
If >0, update those individually by ID.
