# Pipeline Execution Pitfalls — Crypto Scout

Lessons from Sep 19 2026 cycle and prior sessions. Complements pitfalls in SKILL.md.

## Subprocess DB Queries Return Empty Output Silently

When running `psql` via `subprocess.run(capture_output=True, timeout=N)` in pipeline scripts, killed/timed-out queries return **empty stdout** with the error in stderr.

**Sep 19, 2026 repro:** Scoped query `SELECT lower(email) FROM people.emails WHERE source='crypto-scout'` with `timeout=30` returned 0 rows — even though `people.emails` has 3,143+ crypto-scout rows. The enrichment pipeline was consuming DB connections. Full-table scan also returned 0 (timed out on 7M+ rows).

**Fix:**
1. Check `r.returncode` — non-zero means failure
2. Check `r.stderr` — contains the actual error (timeout, connection reset)
3. Verify with a sanity query (`SELECT 1`) before trusting empty results
4. Use longer timeouts (60s+) for DB queries under pipeline load
5. Write query output to temp files, verify file size before parsing

## Check Existing Scripts Before Building Custom Pipelines

The skill's `scripts/` directory has production-ready scripts with proven error handling:
- `crypto_scout_cycle.py` — extract + dedup + write SQL (idempotent)
- `crypto_scout_full_pipeline.py` — all-in-one clone to extract to dedup to insert
- `crypto_scout_targeted_cycle.py` — current production script
- `cs_filter_cycle90.py` — quality filtering post-insert
- `crypto_scout_midsize.py` / `crypto_scout_midsize_v2.py` — cron-safe mid-size variant

**Sep 19, 2026 lesson:** Built custom pipeline from scratch instead of checking `scripts/` first. Existing scripts handle DB dedup, error recovery, and quality scoring. Always check `scripts/` first.

## DB Connection Pool Exhaustion Under Pipeline Load

When the enrichment pipeline (4+ enricher instances) is running alongside a scout cycle, DB connections are scarce. Both `psql` and `psycopg2` connections can silently timeout or fail. **Fix:** Pre-flight: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='successbrian' AND pid != pg_backend_pid() AND state='idle';` before running batch operations.

## Psql Multi-Line SQL: Use Dollar-Quoted Strings

Regular single-quoted SQL strings with newlines and embedded quotes fail with "INSERT has more target columns than expressions" (unescaped single quotes inside content split the VALUES). **Fix:** Use dollar-quoted strings `$BODY$...$BODY$` for long content, or use `psycopg2` with parameterized queries.