# Python `%` String Formatting + `.replace()` Operator Precedence Pitfall

**Date:** Aug 30, 2026 | **Cycle:** oliabo-chicago scout cycle | **Severity:** Runtime crash — blocks entire cycle script

## Problem

When building SQL INSERT strings for `lead_scraper.agent_reports` via `psql` subprocess calls,
escaping single quotes with `.replace("'", "''")` **on the same line as `%`-string formatting**
causes a `AttributeError: 'tuple' object has no attribute 'replace'` crash.

## Root Cause

Python's `.` (method access / attribute lookup) binds **tighter** than `%` (string formatting operator).
So the expression:

```python
summary_text = "cycle %d: %s" % (TS, desc).replace("'", "''")
```

is parsed by Python as:

```python
summary_text = ("cycle %d: %s") % ((TS, desc).replace("'", "''"))
```

i.e., `.replace()` is called on the **tuple** `(TS, desc)` — not on the result of `%` formatting.
Tuples have no `.replace()` method, so Python raises:

```
AttributeError: 'tuple' object has no attribute 'replace'
```

The error surfaces at **runtime** (not at parse time), so a script can pass linting and still crash
when this specific line executes.

## Fix

Split into two statements so `%` formatting completes first, then call `.replace()` on the result:

```python
# ❌ CRASHES — .replace() binds to tuple before % formatting
summary_text = "cycle %d: %s" % (TS, desc).replace("'", "''")

# ✅ WORKS — formatting completes, then replace() on the resulting string
summary_text = "cycle %d: %s" % (TS, desc)
summary_text = summary_text.replace("'", "''")
```

## When This Applies

Any cron-mode A2A cycle script that:
1. Builds SQL strings with `%`-style formatting (not f-strings or `.format()`)
2. Then escapes single quotes via `.replace()` on the same line

This is common in the `agent_reports` INSERT pattern where the `summary` text is
built from cycle variables and then SQL-sanitized before being interpolated into
the INSERT statement.

## Note on f-strings

F-string formatting does NOT have this issue because f-strings produce the final
string at compile time (no `%` operator involved):

```python
# ✅ Safe — f-string produces a string, .replace() works on it
summary_text = f"cycle {TS}: {desc}"
summary_text = summary_text.replace("'", "''")

# Also safe — single expression chain on f-string result
summary_text = f"cycle {TS}: {desc}".replace("'", "''")
```

The pitfall only affects `%`-style formatting due to the operator precedence interaction
between `%` and `.`.

## Reproduction

```python
# Reproduce the crash
TS = 12345
desc = "test"
try:
    summary_text = "cycle %d: %s" % (TS, desc).replace("'", "''")
except AttributeError as e:
    print("CRASH:", e)
    # Output: CRASH: 'tuple' object has no attribute 'replace'
```