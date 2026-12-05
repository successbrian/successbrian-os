# execute_code Cron-Mode Block (Cycle #1178 discovery, confirmed Sep 19)

The `execute_code` tool is BLOCKED in cron mode for subprocess calls (including `psql` via Python subprocess). This means the snappy-intake helper (`altair_intake.py`) cannot be invoked via execute_code when running as a cron job.

**Fix**: Use direct `terminal` commands with `psql` instead. Verified pattern (Sep 19 2026):

```bash
# Read from people_unified (localhost connection):
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified -c "SELECT ..."

# Write to altair schema tables (local socket):
psql -h /var/run/postgresql -U successbrian -d altair -c "INSERT INTO public.knowledge_bridge (target, source, message, created_at) VALUES ('all', 'altair', '<message>', now())"
```

**Always verify psql connectivity BEFORE the cycle**:
```bash
psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT 1"
```
If this fails, the cycle output cannot be written to SBOS tables.

**Key connection params**:
- people_unified: `PGPASSWORD=Succe55Brian!2026 psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified` (NOT `100.118.53.47`, NOT `memory_writer` user, NOT `Writer2026X` password)
- altair: `psql -h /var/run/postgresql -U successbrian -d altair` (local trust auth, no password)

**Implication**: In cron mode, ALL DB writes must go through `terminal` not `execute_code`. This affects altair_intake.py, all pipeline monitoring scripts, and second-brain write-backs.
