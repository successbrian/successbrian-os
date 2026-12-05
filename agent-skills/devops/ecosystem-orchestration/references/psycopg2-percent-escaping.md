# Psycopg2 Percent Escaping — LIKE Clauses in Parameterized Queries

**Symptom:** `IndexError: tuple index out of range` or `IndexError: list index out of range` when executing a parameterized query containing `%` characters in LIKE patterns.

## Root Cause

Psycopg2 uses `%s` as parameter placeholders. A literal `%` in a LIKE clause (e.g., `LIKE '%@%'`) gets interpreted as an incomplete placeholder, causing the parameter binding to fail.

## Fix: Double the Percent Signs

Use `%%` instead of `%` in LIKE patterns:

```python
# BROKEN — IndexError
cur.execute("""
    SELECT * FROM leads 
    WHERE email LIKE '%@%'
    LIMIT %s
""", (10,))

# FIXED — double the percents
cur.execute("""
    SELECT * FROM leads 
    WHERE email LIKE '%%@%%'
    LIMIT %s
""", (10,))
```

## When Building Queries Dynamically

If the LIKE pattern is constructed from variables, double the percents in the pattern string:

```python
where = "email LIKE '%%@%%'"  # hardcoded
# OR
pattern = f"%{domain}%"  # user-provided
where = f"email LIKE %s"
params = [pattern]  # pattern already has single %, passed as param = safe
```

The rule: literal `%` in SQL that isn't a parameter placeholder → `%%`. Values passed as parameters (%s) → single `%` is fine.

## Real Failures (Jul 27-28)

- `send_outreach.py`: 3 iterations of the same IndexError before identifying the LIKE escaping issue
- `prioritize_leads.py`: same pattern, fixed by using `%%@%%`
- Any query filtering leads by email pattern will hit this
