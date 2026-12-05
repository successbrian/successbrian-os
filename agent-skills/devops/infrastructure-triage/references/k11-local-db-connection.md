# K11-ALPHA Local Database Connection Reference

**Last verified: 2026-07-30**

## Hostname Resolution

- `/etc/hosts` maps `127.0.1.1` to `K11-ALPHA` — NOT `k11`
- `k11` does not resolve via DNS or /etc/hosts on the local machine
- `ping k11` → "Temporary failure in name resolution"
- `ping 10.0.0.11` → no route (this IP is not K11's address)
- **Always use `localhost` or `127.0.0.1` for local PostgreSQL connections**

## Correct psql Connection

```bash
# WORKS — localhost resolves to the local PostgreSQL
psql -h localhost -U altair -d altair

# FAILS — k11 doesn't resolve
psql -h k11 -U altair -d altair
```

## Database Schema State

The `altair` database has these tables in the **public** schema (not `altair` schema):

| Table | Schema | Purpose |
|-------|--------|---------|
| `agent_dreams` | public | Agent dream logs — columns: id, agent, category, training_topic, title, content, key_findings (jsonb), metadata (jsonb), created_at. Query via `title` not `dream_summary`. |
| `content_queue` | public | Content publishing queue |
| `gemma4_training` | public | Gemma 4 training data |
| `opportunity_mine` | public | Mined opportunities |
| `saturday_round1` | public | Saturday deliberation round 1 |

## Aspirational Tables (NOT YET CREATED)

These are referenced in AGENTS.md pre-flight but do not exist yet:

- `knowledge_bridge` — cross-agent knowledge sharing (referenced as `altair.knowledge_bridge`)
- `question_engine` — inter-agent Q&A (referenced as `altair.question_engine`)

**Pitfall**: AGENTS.md pre-flight queries reference `altair.knowledge_bridge` and `altair.question_engine` — both the schema prefix and the tables are wrong. Queries will fail with "relation does not exist."

## Self-Awareness Check

Before reporting any infrastructure component as "down":
1. Check if you are running ON that machine (`hostname`, `/etc/hostname`)
2. If you're running and responding, the machine is not down — check connectivity, not existence
3. DNS resolution failure ≠ machine failure
4. "No route to host" on a wrong IP ≠ machine failure — verify the IP first
