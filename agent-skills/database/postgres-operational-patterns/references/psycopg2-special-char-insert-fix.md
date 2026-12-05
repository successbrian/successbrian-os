# psycopg2 Special-Character Insert Fix (Sep 18 2026)

## Problem
Building SQL via f-strings with person data containing accented characters (Lacoursiere, NicoIo), @ signs (Abdel @ StarkWare), or embedded quotes produces broken RAISE NOTICE / string-literal syntax in DO-block SQL.

## Working Pattern — psycopg2 parameterized queries

```python
import psycopg2

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

for first, last, email, repo in candidates:
    cur.execute(
        "INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, extra_data) VALUES (%s, %s, 'crypto-scout', ARRAY['crypto','bitcoin','developer'], 'new', %s, json_build_object('repo', %s, 'source', 'GitHub commit extraction')) RETURNING id",
        (first, last, email, repo)
    )
    pid = cur.fetchone()[0]
    cur.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'crypto-scout') ON CONFLICT DO NOTHING", (pid, email))
    conn.commit()

cur.close()
conn.close()
```

## Key Points
- Use %s placeholders — psycopg2 handles all escaping automatically
- cur.fetchone()[0] gets RETURNING id without psql command-tag issues
- Works for accented chars, @ signs, special chars — no manual escaping needed
- Verify both tables: SELECT ... FROM people.people p JOIN people.emails e ON e.person_id=p.id