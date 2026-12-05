# Query Patterns & Duplicate Detection (Cycle #346)

## DB Connection (K11-Alpha)

The `people_unified` database lives on this host (localhost). Connection methods that work:

```bash
# Method 1: successbrian user (TCP) — WORKS
psql -h localhost -U successbrian -d people_unified

# Method 2: memory_writer (Unix socket) — FAILS with peer auth
# Peer authentication failed for user "memory_writer"
# DO NOT use unless pg_hba.conf is updated
```

## Mandatory Source Filter

The `people.people` table has ~203M rows. Queries WITHOUT source filtering time out (>15s). ALWAYS include:

```sql
WHERE source IN ('oliabo_edina_recruiter','oliabo_edina_scout','oliabo_edina_search',
                 'six_state_hourly','daily_six_state','web_search_direct',
                 'rightfit_directory','prospect-research','rightfit_personal_training',
                 'oliabo-edina-cron')
```

This hits indexes and returns in <2s. Without it, even a `COUNT(*)` times out.

## Phone Number Detection

PostgreSQL regex `!~` has escaping issues when passed through Python subprocess. The regex `'^[0-9+\(\)\- ]+$'` fails with "invalid regular expression: invalid character range."

**Use this instead:**
```sql
AND primary_email LIKE '%@%' 
AND primary_email NOT LIKE '%,%'
```

This catches all email-looking strings without regex. Phone numbers (no @) are naturally excluded. Multi-email rows (with commas) are also excluded.

## Dedup Query Pattern

To check if names are already deployed, search the leads file:

```bash
grep -c "Name Pattern" /home/successbrian/gotbackup-agent-output/leads-found.md
```

For batch checking, use search_files with target="content" on the leads file with multiple name patterns pipe-separated.

## Duplicate Deployments Found (Cycle #346)

- **Audrey Long**: #2958 (Cycle 310) AND #3225 (Cycle 341) — deployed twice
- **Andy** (Function MN): #3217 (Cycle 340) AND #3237 (Cycle 342) — deployed twice

Root cause: dedup only checked recent cycles, missed older entries. Fix: always search ENTIRE leads file, not just last N cycles.

## Cross-State Pipeline (As of Cycle #346)

| State | First Deployed | Lead Count |
|-------|---------------|------------|
| MN | Cycle #1 | ~1,500+ |
| NE | Pre-#271 | ~10+ |
| IA | #3247 (Porterfield) | ~5+ |
| ND | #3265 (Neibauer) | ~2+ |
| SD | #3266 (Marchand) | ~2+ |
| WI | #3278 (Anderson) | 1 |

New geos in Cycle #346: Duluth MN, Sioux City IA.
New sub-verticals: Pilates Studio Owner, Life Coach/CEO.
