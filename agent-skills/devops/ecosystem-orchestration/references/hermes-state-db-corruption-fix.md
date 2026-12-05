# Hermes state.db Corruption Fix

## Symptoms
- Agent logs: "database disk image is malformed"
- VACUUM fails: "btreeInitPage() returns error code 11"
- "FTS corruption" warnings in agent log
- Gateway cannot write state, cron jobs fail with "session storage could not be written"

## Root Cause
FTS (Full-Text Search) indexes on Hermes's SQLite state.db grow unbounded for active agents. WAL corruption from unclean shutdowns or disk-full events. FTS tables (`messages_fts_trigram_content`, `messages_fts`) can reach 90%+ of a 21GB database.

## Fix Procedure

```bash
# 1. Identify the corrupt state.db
ls -lh ~/.hermes/profiles/<profile>/state.db

# 2. Check which tables are readable (FTS will fail first)
for tbl in $(sqlite3 ~/.hermes/profiles/<profile>/state.db ".tables" 2>/dev/null); do
  count=$(sqlite3 ~/.hermes/profiles/<profile>/state.db "SELECT COUNT(*) FROM $tbl;" 2>/dev/null)
  echo "$tbl: $count"
done

# 3. Rename corrupt DB (preserves it for debugging)
mv ~/.hermes/profiles/<profile>/state.db \
   ~/.hermes/profiles/<profile>/state.db.corrupt.$(date +%Y%m%d%H%M%S)

# 4. Restart gateway (systemd will create fresh DB)
sudo systemctl restart hermes-gateway-<profile>

# 5. Kill stale gateway process if still running
ps aux | grep "<profile>.*gateway" | grep -v grep
# Note the PID from the old gateway
sudo kill -9 <stale_pid>

# 6. Verify new DB is small and healthy
ls -lh ~/.hermes/profiles/<profile>/state.db
# Should be < 100MB for a fresh gateway
```

## Known Patterns

| Profile | DB Size When Corrupt | FTS Rows |
|---------|---------------------|-----------|
| oliabo-edina | 21GB | 1.4M rows |
| altair | 9.3GB | ~1M rows |
| oliabo-lead | 6.7GB | ~500K rows |

## Prevention
Monitor state.db sizes. Active outreach agents (oliabo-edina, oliabo-lead) accumulate fastest. Consider periodic vacuum if disk space allows, or accept periodic corruption/recovery cycle for very active agents.

## Profile Names for Common Agents
- `oliabo-edina` → Edina MN outreach
- `oliabo-lead` → Lead generation
- `oliabo-chicago` → Chicago outreach
- `oliabo-atlanta` → Atlanta outreach
- `dealsdesk` → Hardware sourcing
- `meghan-alpha` → Meghan's agent
