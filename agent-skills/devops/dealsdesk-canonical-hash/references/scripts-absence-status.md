# Bundled Scripts — Deployment Status (Sep 19, 2026)

All five scripts listed below are bundled with the `dealsdesk-canonical-hash`
skill package but are **absent** from the runtime collab path
(`/home/successbrian/collab/dealsdesk-canonical-hash/scripts/`).

When running canonical-hash operations, use the manual verification and
summary-log update procedures documented in SKILL.md instead.

## Confirmed Absent

| Script | Purpose | Absent Since |
|--------|---------|-------------|
| `scripts/verify_backfill.sh` | One-command verification (tables, coverage, recent activity, verdict) | Sep 5, 2026 |
| `scripts/verify_backfill_cron.sh` | Cron-safe single-command verification (no heredocs, no execute_code) | Sep 5, 2026 |
| `scripts/verify_backfill_manual.sh` | Consolidated manual verification (table checks, all-listing unindexed count, recent parsed_at) | Sep 5, 2026 |
| `scripts/verify_summary_log.py` | Post-run validation of last summary-log entry (format, trailing newline, pitfall chars) | Sep 17, 2026 |
| `scripts/update_summary.sh` | Cron-safe summary-log update automation (timestamp, DB count, entry construction, Python validation, conditional append) | Sep 19, 2026 |

## Fallback Procedures

**Verification (instead of `verify_backfill.sh` or `verify_backfill_manual.sh`):**
Run individual psql queries via `terminal` + `psql -h localhost -U successbrian -d ecosystem_central`:
- Table existence: `SELECT tablename FROM pg_tables WHERE schemaname='public' AND tablename IN ('marketplace_listings','listing_hash_index','products','builds','build_components') ORDER BY tablename;`
- Unindexed count: `SELECT COUNT(*) FROM marketplace_listings ml LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id WHERE lhi.listing_id IS NULL;`
- Recent activity: `SELECT COUNT(*), MAX(parsed_at) FROM listing_hash_index WHERE parsed_at >= now() - interval '5 minutes';`

**Summary-log update (instead of `update_summary.sh`):**
Use the manual transaction-shaped append documented in
[Append-entry Validation](SKILL.md#append-entry-validation) in SKILL.md.
Build entry in bash → validate timestamp with `[[ =~ ]]` → validate entry
components via a temporary Python script file (handles UTF-8 em dash) →
append in bash with `printf '\n%s\n' "$entry"`.

**Post-run log verification (instead of `verify_summary_log.py`):**
Use `python3 -c "from pathlib import Path; ..."` (single line, double-quoted)
to check trailing newline byte `0x0a`, entry format match, em dash/pipe
presence, absence of validation rejection lines.
