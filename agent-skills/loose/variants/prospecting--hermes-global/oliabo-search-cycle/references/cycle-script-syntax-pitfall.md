# Cycle Script Syntax Validation - Pitfall

## Problem
Python indentation in multi-line f-strings causes `IndentationError` when continuation lines are accidentally indented.

## Error Pattern (Jul 19, 2026)
```python
wc = query_db(f"""SELECT COUNT(*) FROM people.people p
    JOIN people.pipelines pl ON p.id = pl.person_id
    WHERE pl.pipeline = 'oliabo_fresno'...
    """)
    report["wellness_leads"] = int(wc) if wc else 0  # INDENTATION ERROR
```

## Solution
Align continuation lines with the code block indentation:
```python
wc = query_db(f"""SELECT COUNT(*) FROM people.people p
    JOIN people.pipelines pl ON p.id = pl.person_id
    WHERE pl.pipeline = 'oliabo_fresno'...
    """)
report["wellness_leads"] = int(wc) if wc else 0  # CORRECT
```

## Pre-Flight Validation
```bash
# Before cron execution, validate syntax:
python3 -m py_compile script.py

# Or run in foreground first to catch errors
```

## Working Reference
See `scripts/oliabo-fresno-autonomous-cycle.py` - verified fixed Jul 19, 2026.