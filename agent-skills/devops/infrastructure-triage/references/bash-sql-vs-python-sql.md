---
name: infrastructure-triage/references/bash-sql-vs-python-sql
description: Class-level pitfalls when writing SQL through bash — $N shell expansion eating variables, wrong column names, and the cross-table ownership trap. Use whenever a script touches postgres from bash.
---

# Bash SQL vs Python SQL — When Bash Loses

Captured from three consecutive failed attempts in the same session (2026-08-27) where bash was eating `$N` in SQL parameter values. The lesson is class-level: any time you write SQL that contains user-provided or message-derived content (dollar amounts, template variables, anything that looks like a shell variable), use Python with `psycopg2` parameter binding, not bash with a heredoc.

## Pitfall 1 — `$N` shell expansion eats your data

```bash
# WRONG: $49 gets expanded to empty (variable $4 followed by literal 9)
psql -c "INSERT INTO t (amount) VALUES ('$49')"
# Stored as: 9
```

Any `$` in your SQL that's not a known shell variable gets **expanded to empty** (or to a positional param if numeric). Your data is silently corrupted. No error, no warning — just wrong values in the DB.

**Affected content:** prices, dollar amounts, version-like strings (`$1.50`, `$150+`, `$25 commission`), anything `$\d+` or `${...}`.

**Fix:** use Python with `%s` placeholders and pass values as parameters:

```python
import psycopg2
conn = psycopg2.connect(host="100.118.53.47", user="memory_writer", password="Writer2026X", dbname="ecosystem_central")
cur = conn.cursor()
cur.execute("INSERT INTO t (amount) VALUES (%s)", (49,))  # safe
conn.commit()
```

**Alternative** if you must use bash: write the SQL to a file first, then `psql -f file.sql`. The file contents are not subject to shell expansion.

## Pitfall 2 — Wrong column name assumed, not verified

The `knowledge_bridge` table has a column called `target_agent`, not `target`. Easy to miss. The `deep_research_ideas` table doesn't have a `title` or `tags` column — it has `idea_text`, `submitted_by`, `financial_impact`, and `priority_score`.

**Fix:** always `\d <table>` (or `information_schema.columns`) before writing the first INSERT. It costs 2 seconds and prevents an entire debugging cycle.

```bash
psql -c "\d public.knowledge_bridge"
# Look for: target_agent (NOT target)
# Look for: source_agent, message, urgency, created_at
```

```bash
psql -c "\d public.deep_research_ideas"
# Real columns: id, idea_text, theme, submitted_by, financial_impact,
#               priority_score, status, selected_date, research_session_id,
#               outcome, created_at, blocked_reason
```

## Pitfall 3 — Cross-table ownership trap

Different tables in the same DB are owned by different roles. An INSERT that works for one table fails for another:

| Table | Owner | Operational writer |
|-------|-------|-------------------|
| `public.knowledge_bridge` | successbrian | memory_writer (after GRANT) |
| `public.deep_research_ideas` | altair | memory_writer + successbrian (after GRANT) |
| `public.decision_registry` | altair | needs GRANT for non-owners |
| `public.agent_dreams` | successbrian | — |

**Symptom:** `ERROR: permission denied for table X` even though you successfully SELECT from it.

**Fix:** the cross-table writer is `memory_writer@100.118.53.47` (NOT local socket). To grant a new role write access:

```sql
-- Run as postgres superuser
GRANT INSERT, SELECT, UPDATE, DELETE ON public.<table> TO <role>;
GRANT USAGE, SELECT ON SEQUENCE <table>_id_seq TO <role>;
```

Always grant the sequence permission too — INSERT fails on `nextval()` without it.

## Pitfall 4 — `ALTER SYSTEM` cannot run in a transaction block

If you wrap multiple `psql -c` statements in a transaction, `ALTER SYSTEM SET` errors:

```
ERROR:  ALTER SYSTEM cannot run inside a transaction block
```

**Fix:** run each `ALTER SYSTEM` in its own `psql -c` invocation, or use `sudo -u postgres psql -d <db> -c "ALTER SYSTEM SET ..."` for a single statement.

## The 30-second pre-flight checklist

Before any new SQL-in-bash work:

1. `[ -n "$DB_NETWORK" ] || DB_NETWORK="host=100.118.53.47 user=memory_writer password=Writer2026X dbname=ecosystem_central"`
2. `PGPASSWORD=Writer2026X psql "$DB_NETWORK" -c "\d <table>"` — verify column names
3. `PGPASSWORD=Writer2026X psql "$DB_NETWORK" -c "SELECT grantee, privilege_type FROM information_schema.table_privileges WHERE table_name='<table>';"` — verify grants
4. If data contains `$` or `${}` → switch to Python
5. If using `ALTER SYSTEM` → one statement per `psql -c`

## When bash IS fine

- Read-only queries with no user-derived content: `psql -c "SELECT ..."` — bash doesn't touch the result rows.
- Configuration queries where you control the literal text and it's been tested.
- Quick ad-hoc DB inspection during triage.

## When Python is required

- Any INSERT/UPDATE with user-provided text (form input, message body, extracted value).
- Anything with `$`, `${}`, backticks, or shell-metacharacter text.
- Any loop that runs the same query many times.
- Any work that needs to be idempotent and verified — Python's `cur.rowcount` and `fetchone()` give you ground truth that bash can't.

## Related

- `references/ollama-llama-server-zombie.md` — has its own SQL pitfalls via systemd caps
- `references/external-sql-schema-verification.md` — when an LLM gives you SQL, verify it against the live schema
- `references/durable-fixes-aug27-2026.md` — concrete examples of these pitfalls in action
