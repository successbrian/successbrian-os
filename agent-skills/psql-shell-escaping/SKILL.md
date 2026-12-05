---
name: psql-shell-escaping
description: psql -c fails on semicolons, parens, quotes in values.
version: 1.0.0
author: Altair (curator)
tags: [psql, shell, escaping, sql, insert-update, pitfall]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# psql -c Shell Escaping Pitfalls

When running `psql -c "INSERT INTO ... VALUES (...)"` from terminal, text values containing semicolons, parentheses, or single quotes will corrupt or truncate the SQL statement. This is a recurring trap across all databases.

## Symptoms

| Character in text | Error/Behavior | Example |
|-------------------|----------------|---------|
| `;` (semicolon) | psql treats it as end of statement, truncates INSERT | `VALUES ('text; more text')` → INSERTs only `text` |
| `(` or `)` (parens) | Bash subshell interpretation error | `/usr/bin/bash: eval: line 3: syntax error near unexpected token ')'` |
| `'` (single quote) | Quote boundary conflict, SQL syntax error | `VALUES ('O\'Brien')` → syntax error |
| `"` (double quote) | Shell quote boundary if wrapped in `"..."` | `psql -c "INSERT INTO ... VALUES (\"text\")"` |

## Safe Alternatives

### Option 1: Heredoc (recommended for simple queries)
```bash
psql -h localhost -U successbrian -d ecosystem_central <<'EOF'
INSERT INTO table (col) VALUES ('text with (parens), quotes, and; semicolons');
EOF
```
The `<<'EOF'` heredoc with **quoted delimiter** passes content verbatim — no shell expansion, no subshell interpretation.

### Option 2: Python psycopg2 (recommended for complex/programmatic queries)
```python
import psycopg2
conn = psycopg2.connect(host='127.0.0.1', port=5432, dbname='ecosystem_central', user='successbrian')
cur = conn.cursor()
cur.execute(
    "INSERT INTO table (col) VALUES (%s)",
    ("text with (parens), quotes, and; semicolons")
)
conn.commit()
cur.close()
conn.close()
```
Parameterized queries handle all special characters correctly.

### Option 3: Dollar-quoted strings (PostgreSQL-native, with bash caveat)
```bash
psql -h localhost -U successbrian -d ecosystem_central -c "INSERT INTO table (col) VALUES ($T$text with (parens), quotes$T$);"
```
**CRITICAL CAVEAT (2026-11-04):** When using `$T$` with `psql -c`, bash itself processes the dollar signs BEFORE PostgreSQL sees them. If your text content contains `(` or `)`, bash's subshell parser will mangle the command first. **Use heredoc (`<<'EOF'`) instead of `-c` with `$T$` when content has parens.** The `$T$` approach only works reliably with `psql` reading from stdin (not `-c`) or when content has no shell-special characters.

## When to Use Each

| Scenario | Use |
|----------|-----|
| Interactive one-off query | Heredoc |
| Script/automation with variables | psycopg2 |
| Quick ad-hoc with no special chars | `psql -c` is fine |
| Text contains parens/semicolons/quotes | Heredoc or psycopg2 |
| Text contains parens AND using $T$ | Heredoc or psycopg2 — $T$ with -c FAILS on bash subshell |

## References

- See `references/psql-insert-failure-transcripts.md` for real failure examples and error messages.