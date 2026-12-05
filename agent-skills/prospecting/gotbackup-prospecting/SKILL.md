---
name: gotbackup-prospecting
description: Got Backup lead prospecting workflow and best practices
version: 2.90.0
author: Altair
created_by: agent
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Got Backup Lead Prospecting

Recurring heartbeat task: find Got Backup prospects from the SuccessBrian ecosystem databases. Runs autonomously via cron. RESEARCH ONLY — never contact anyone.

## Key Updates (Cycle #739)

### Database Connection — CORRECTED (Cycle #749)
**The `people.people` table EXISTS** — it lives in schema `people`, table `people`, accessed via:
```bash
# Via Unix socket (default, no -h flag needed):
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -F "|" -c "SELECT ..."

# Or via localhost (from cron env, hostname resolves):
psql -h localhost -U postgres -d people_unified -t -A -F "|" -c "SELECT ..."
```

### Active Source Tables (Cycle #749 Verified)
The `people.people` table **DOES EXIST** — fully qualified as `people.people`. Viable sources for Got Backup prospecting:

| Table | Rows | Professions | Notes |
|-------|------|-------------|-------|
| `people.people` | `source` column | `npi_atlanta`, `npi_chicago`, `npi_fresno`, `npi_fresno_metro`, `npi_nashville`, `atlanta_church_staff`, `atlanta_search`, `cslb_contractors`, `plsas_staff_directory`, `fastexpert_realtor`, `lslbc_la_contractors` | Primary table — 100k+ rows. Schema: `people.people`. Source names in `source` column. Key filters: `occupation ILIKE '%nurse%'`, `occupation ILIKE '%pastor%'`, `occupation ILIKE '%teacher%'`, `occupation ILIKE '%realtor%'`. Use `NOT IN (deployed_ids)` for dedup. |
| `lead` | `pipeline` column | FL real estate, crypto_intelligence | ~5k rows |
| `oliabo_edina_leads` | — | Wellness/fitness Grade A/B | ~111 rows, Edina MN |

### Effective Query Patterns (Cycle #749)
```sql
-- Connect to people.people
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -F "|" -c "SELECT ..."

-- Nurses: npi_nashville (16k available)
SELECT id, first_name, last_name, occupation, city, state, primary_email
FROM people.people
WHERE source = 'npi_nashville'
  AND occupation ILIKE '%nurse%'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND primary_email IS NOT NULL AND primary_email LIKE '%@%'
  AND first_name != last_name
  AND id NOT IN (deployed_id1, deployed_id2, ...)
ORDER BY id DESC LIMIT 10;

-- Real Estate Agents: fastexpert_realtor (669 available, virgin source)
SELECT id, first_name, last_name, occupation, city, state, primary_email
FROM people.people
WHERE source = 'fastexpert_realtor'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND primary_email IS NOT NULL AND primary_email LIKE '%@%'
  AND first_name != last_name
  AND id NOT IN (deployed_ids)
ORDER BY id DESC LIMIT 10;

-- Licensed Contractors: lslbc_la_contractors (3788 available, virgin source)
SELECT id, first_name, last_name, occupation, city, state, primary_email
FROM people.people
WHERE source = 'lslbc_la_contractors'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND primary_email IS NOT NULL AND primary_email LIKE '%@%'
  AND first_name != last_name
  AND id NOT IN (deployed_ids)
ORDER BY id DESC LIMIT 10;

-- Count records by source
SELECT source, COUNT(*) FROM people.people WHERE source IS NOT NULL GROUP BY source;
```

### Virgin Sources Available (Cycle #749)
- `fastexpert_realtor` — 669 Real Estate Agent records (TN, IL markets)
- `lslbc_la_contractors` — 3,788 Licensed Contractor records (TX, LA markets)
- `church_staff` — 34 church staff records (use occupation filter for pastors)

### Water Heater Lead Source — Cross-Sell Pipeline (Aug 2026)
New leads generated via water heater survey campaigns and synced to people_unified:

**Pipeline:**
1. `generate_survey_leads.py` → populates `waterheater_db.leads` (1,375+ leads)
2. `lead_retention_cross_sell.py` → fetches 500 unconverted leads, syncs to `people.people`, matches cross-sell products
3. Non-converting WH leads → cross-sell to Got Backup, Oliabo Prima, ADT, LifeLock

**Key schema facts:**
- `people.people.primary_email` (NOT `email`) — use for upserts
- `extra_data` JSONB stores water heater specifics: `extra_data->'water_heater'->>'zone_code'`
- `source = 'water_heater_survey'` marks synced WH leads
- Use `ON CONFLICT DO NOTHING` to avoid duplicate emails

**Verification:**
```sql
-- WH leads synced to people_unified
SELECT COUNT(*) FROM people.people WHERE source = 'water_heater_survey';

-- Sample with water heater data
SELECT first_name, state, lead_score,
       extra_data->'water_heater'->>'zone_code' AS zone
FROM people.people WHERE source = 'water_heater_survey' LIMIT 3;
```

**Cron:** `daily_lead_retention_cross_sell` runs at 9 AM — syncs up to 500 unconverted WH leads per day

### Category Breakdown — Cycle-Specific Only
The "### Category Breakdown (Cycle #N)" section should list **only the professions added in the current cycle**, not cumulative totals. Each cycle's breakdown is independent.

## Lead Entry Format — CRITICAL: 9-Pipe Single-Line Format (Current as of Cycle #1156+)

Each lead entry is a **single line** with a **9-pipe prefix** in `/home/successbrian/gotbackup-agent-output/leads-found.md`:

```
||||||||| {id} | **{first_name} {last_name}** | {profession} | {location} | {reason} | people_unified.{table} / {source} | {email} ||
```

### 9-Pipe Prefix (CURRENT FORMAT)
- **9 pipes** (`|||||||||`) before the ID — this is the current correct format (Cycle #1156+)
- 7 pipes (`|||||||`) or 8 pipes (`||||||||`) was used in older cycles
- `build_lead_row()` in cycle scripts produces exactly 9 leading pipes + 2 trailing pipes (`||`)
- **Verify against the regex**: `\|\|+\s+(\d{6,})\s*\|` — `ID_RE` matches any run of 2+ pipes, so it works across all historical formats. But new entries MUST use 9 pipes for consistency.
- Header uses `|||||||||||||` (13 pipes) — a different format, do not confuse with lead lines
- Footer wraps the entire line with a single leading `|` and trailing `|`
- The file has mixed historical formats (varying pipe counts) — **match the current 9-pipe format for new entries**

### Single-Line Per Lead (no markdown tables)
- Each prospect = exactly ONE line — no multi-line markdown table rows
- Pipe (`|`) is the column separator
- Columns: ID, **Name**, Profession, Location, Why Got Backup, Source, Email
- Bold the name with `**name**`
- Source column includes the DB table path: `people_unified.{table} / {source_name}`
- Use synthetic sequential IDs (901001001+) for prospects without real DB IDs

### File Safety — ALWAYS Read Before Write
- Before using write_file on leads-found.md, read the current content first (read_file with no offset)
- The system will warn if the file was previously read with pagination — heed that warning
- Use append-only (terminal heredoc) when possible to avoid accidental overwrites
- Safety-First Workflow:
  1. Verify source activity with count queries
  2. Read current leads-found.md state
  3. Append new leads using heredoc or read-then-write
  4. Never use write_file without reading first

## Critical Pitfall: primary_email NOT Viable for MT/ID/WY (Aug 29, 2026)
`primary_email` coverage in Montana is **0.03%** (248/724,355). For MT/ID/WY regional outreach, use:
- **SMS**: extract phones from `extra_data->'msv_phones'` (JSON string array)
- **Direct mail**: extract addresses from `extra_data->'msv_addresses'` (JSON string array)
- **Email**: only the `people.emails` JOIN table (468 preverified + 29 verified statewide)
- **Homeowner proxy**: FEC donor sources (`fec_donor_*`) are valid homeowner proxies for this region

Full probe results: `references/mt-id-wy-prospecting-db-intel.md`

## References
- `references/cycle-807-learnings.md` — Cycle #807: 6-source query pattern, 3-pipe format reality, duplicate prevention, temp table vs direct query performance, npi_individual_minneapolis specialty handling, verification script as source of truth (Aug 2026)
- `references/water-heater-sync-schema.md` - WH lead sync schema mappings and JSONB patterns (Aug 2026)
- `references/active-sources-cycle766.md` - Currently verified sources (Cycle #766)
- `references/active-sources-cycle731.md` - Historical (Cycle #731)
- `references/cycle-731-workflow-pattern.md` - Detailed workflow and templates
- `references/cycle-740-people-people-rediscovery.md` - Cycle #740: tag-aware source discovery, new MN/TN sources
- `references/cycle-749-people-people-discovery.md` - Cycle #749: people.people table confirmed, virgin sources fastexpert_realtor + lslbc_la_contractors discovered
- `references/cycle-1156-1159-format-and-template-pitfalls.md` - 9-pipe format correction (was documented as 8-pipe), docstring template propagation bug when cloning cycle scripts, npi_atlanta state fallback console-vs-file discrepancy
- `references/pipeline-exhaustion-cycle327.md` - Historical context on source exhaustion