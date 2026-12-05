# SQL Execution Pitfalls — Cron Mode

Verified Sep 17 2026. Applies whenever running SQL via terminal in cron or unattended contexts.

## Pitfall: psql -c Shell Escaping

Complex INSERT/UPDATE statements with parentheses, colons, dashes, or special characters FAIL via `psql -c "..."` even when quoting looks correct. The shell interprets special characters before psql sees them.

**Error pattern:** `/usr/bin/bash: eval: line 3: syntax error near unexpected token`

**Fix:** Write SQL to a file, then use `psql -f`:

```bash
cat > /tmp/health_log.sql << 'SQLEOF'
INSERT INTO public.monitoring_system_health (...) VALUES (...);
SQLEOF
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f /tmp/health_log.sql
```

Key points:
- Use **single-quoted heredoc delimiter** (`'SQLEOF'`) to prevent shell expansion of `$`, backticks, etc.
- Clean up temp files: `rm -f /tmp/health_log.sql`
- SQL is valid — the failure is purely shell escaping.

## Verification Pattern for Cron-Mode Changes

When running as a cron job (no user present, `execute_code` blocked for subprocess calls), verify all changes landed by writing a verification script and running it via terminal:

```bash
python3 /tmp/verify-script.py
```

Should: (1) query each target table to confirm INSERT/UPDATE took effect, (2) verify key field values, (3) check file-system artifacts exist, (4) report PASS/FAIL per check.

**Python pitfall:** `"1" in "2"` is `True` (substring) — use `int()` for count comparisons.

## Related
- `references/table-existence-pre-flight.md` — verify table exists before querying
- SKILL.md — Technical Pipeline Health Check section
