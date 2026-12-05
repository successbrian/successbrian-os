# Database Access — Atlanta Scout

Two PostgreSQL databases serve the Atlanta pipeline, with different access methods and lead counts.

## Database Comparison

| Database | Schema + Table | Access User | Connection Method | Lead Count (Jul 8) |
|----------|---------------|-------------|-------------------|-------------------|
| `ecosystem_central` | `lead_scraper.oliabo_leads` | `memory_writer` | TCP (127.0.0.1:5432) | **63,226** |
| `people_unified` | `people.pipelines` + `people.people` | `successbrian` | Unix socket | **40,068** |

### Key Insight

The raw staging table has **~23K more leads** than the pipelined database. These are raw imported names that haven't been processed through the pipeline linking step. The cycle script (Phase 2) queries `people_unified` for pipeline stats — raw staging counts come only from direct `ecosystem_central` queries.

## Working Connection Patterns

### ✅ People_unified via Unix socket (cycle script pg() function)

```python
cmd = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
       "-d", "people_unified", "-t", "-A", "-c", sql]
```

This is the reliable, tested pattern used by the canonical cycle script at `scripts/a2a-cycle.py`. No password needed — Unix socket peer auth as `successbrian`.

### ⚠️ Ecosystem_central via TCP (manual queries)

Password: `Mem0ry_Wr1t3!2026`

**Critical: The `!` character triggers bash history expansion.** `!2026` is interpreted as "run command #2026 from history." This causes intermittent `password authentication failed` errors.

**Workaround:** Disable history expansion before the command:

```bash
set +H; PGPASSWORD='Mem0ry_Wr1t3!2026' psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central -c "SELECT COUNT(*) FROM lead_scraper.oliabo_leads;"
```

**Known limitations:**
- Simple queries (`SELECT COUNT(*)`) work with `set +H`
- Queries containing SQL single quotes inside the `-c` double-quoted string (`FILTER (WHERE status = 'new')`) may still fail with auth errors
- psycopg2 via Python (even with environment `PGPASSWORD`) also fails — the `!` may be consumed differently by the subprocess, or `pg_hba.conf` rejects TCP from 127.0.0.1 for this user
- **Recommendation:** Write complex queries to a `.sql` file and use `-f` flag, or use the Unix socket as `successbrian` for all production queries

### ❌ Patterns that fail

```bash
# !2026 interpreted as history expansion — fails
PGPASSWORD=your-password-here psql ... -c "SELECT COUNT(*) ... FILTER (WHERE status = 'new')"

# psycopg2 Python — also fails (same auth issue)
import psycopg2
conn = psycopg2.connect(host="127.0.0.1", ..., password="***")

# Tailscale address — SSL required but no pg_hba entry
psql -h 100.118.53.47 -U memory_writer -d ecosystem_central
```

## Known Auth Failure Symptoms

| Error | Likely Cause |
|-------|-------------|
| `password authentication failed for user "memory_writer"` | (1) `!` consumed by bash history expansion, or (2) `pg_hba.conf` rejects TCP from 127.0.0.1 for `memory_writer`, or **(3) Server-side password drifted out of sync with `.pgpass`** — see `references/atlanta/db-password-drift-jul13-2026.md` |
| `no pg_hba.conf entry for host "..." SSL encryption` | TCP connection from Tailscale IP — SSL required but no entry |
| `Peer authentication failed` | Attempting Unix socket as `memory_writer` — peer auth expects OS user to match DB user |

## Quick Reference: Pipeline Query via Working Method

```bash
# Total pipeline leads (people_unified via Unix socket)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';"

# Raw staging count (ecosystem_central via TCP with set +H)
set +H; PGPASSWORD='***' psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central \
  -t -A -c "SELECT COUNT(*) FROM lead_scraper.oliabo_leads;"
```
