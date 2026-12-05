# Pre-Flight Failure Case: Aug 25, 2026 Session

## What went wrong

Agent queried three tables in the `altair` database **without first running `\dt` or `\d`**,
guessing column names that didn't exist. Each failure cost ~1-2 tool-call round-trips to
diagnose and correct.

```
1. SELECT agent_name, ... FROM agent_dreams
   → ERROR: column "agent_name" does not exist
   → ACTUAL column is: agent (text)

2. SELECT sender, message, ... FROM knowledge_bridge
   → ERROR: column "sender" does not exist
   → ACTUAL column is: source (text), message (text)

3. SELECT * FROM question_engine
   → ERROR: relation "question_engine" does not exist
   → TABLE DOES NOT EXIST in this database at all

4. SELECT source_agent, ... FROM event_log
   → ERROR: column "source_agent" does not exist
   → ACTUAL column is: domain (text), not source_agent
```

Additionally, `psql -h k11-alpha` resolved to localhost (127.0.1.1) and failed with
"Connection refused" — the correct invocation from this host is `sudo -u postgres psql -d altair`.

## The fix

Running `\d agent_dreams`, `\d knowledge_bridge`, and `\dt` *after* the errors would have
revealed the correct schema immediately. The 3-step pre-flight (connection → `\dt` → `\d`)
in the skill body would have prevented all four errors.

## Takeaway for future sessions

When querying a database you haven't touched this session:
1. Test connection + list DBs (`\l` or `SELECT datname FROM pg_database`)
2. List tables (`\dt` or `SELECT schemaname, tablename FROM pg_tables`)
3. Inspect columns (`\d table` or `SELECT column_name FROM information_schema.columns`)
4. Then run your actual query

If step 3 reveals an unexpected schema, stop and re-evaluate before writing more SQL.