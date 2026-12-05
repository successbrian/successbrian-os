# psql Connection Method for altair DB

**Confirmed Sep 20 2026**: The Unix socket connection method documented in skill headers FAILS:
```bash
# FAILS: Peer authentication failed for user "successbrian"
psql -h /var/run/postgresql -U successbrian -d altair
```

**WORKING** — use TCP to localhost:
```bash
# Works: uses password auth (pgpass or PG* env vars)
psql -h localhost -U successbrian -d altair
```

**For other users** (e.g. memory_writer for people_unified DB):
```bash
PGPASSWORD=your-password-here psql -h localhost -U memory_writer -d people_unified
```

**Why**: The Unix socket uses peer authentication (maps OS username to PG username). Since successbrian is a PostgreSQL ROLE but not a matching OS user for socket auth, TCP (`-h localhost`) is required for password-based auth.