# Cycle #1177 Sep 20 Findings — Corrections & New Patterns

**Date:** 2026-09-20 | **Session:** cron-20260920 | **Status:** CONFIRMED

---

## Corrections to Existing Skill Claims

### 1. Cron Target Version (CRITICAL CORRECTION)
**Previous claim in skill:** "A: gotbackup (cron runs this)" at `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py`
**Actual:** Cron job (`cron/jobs.json`) runs `python3 /home/agents/workspace/cycle1177_find_apply.py` — the **workspace version**. The gotbackup copy is a backup/fallback, NOT the active cron target.
**Implication:** Always read `cron/jobs.json` to identify the actual cron target before assuming which version is live. The workspace version IS the production version.

### 2. Workspace Version Syntax Error (DEBUNKED)
**Previous claim in DEEP_INVESTIGATION.md:** "Version B also has a syntax issue: the JUNK_DOMAINS dict has an indentation error after line 136."
**Actual:** `ast.parse()` on `/home/agents/workspace/cycle1177_find_apply.py` returns exit 0 — **no syntax error**. The claim was stale/wrong. Always use `ast.parse()` as the authoritative check.

### 3. Database Target
**Previous assumption:** Lead data in `leads_db`
**Actual:** Cycle script connects to `people_unified` (via `psql -h 127.0.0.1 -U memory_writer -d people_unified`). `leads_db` contains only `monitoring_system_health` and `system_health_checks` tables — effectively empty for leads. All lead tables are in `people_unified`.

---

## New Operational Findings

### 4. Cron Cadence Too Aggressive
- **Current schedule:** `*/15 * * * *` (every 15 minutes)
- **Problem:** Source data (cslb_contractors, health-scout, npi_*) is refreshed on hourly/daily cadences, not 15-min. Running the cycle every 15 minutes produces repeated zero-yield cycles, wastes resources, and masks the real issue (source staleness).
- **Recommendation:** Align cron frequency to source refresh cadence (hourly minimum, ideally daily for these sources).

### 5. Missing Cycle Tracking Table
- **Missing:** `gotbackup_cycles` table does not exist in any DB (`altair`, `leads_db`, `people_unified`, `ecosystem_central`)
- **Impact:** No historical per-cycle yield tracking for pattern detection
- **Recommendation:** Create `gotbackup_cycles` table with columns: `cycle_number`, `run_at`, `raw_prospects`, `verified_leads`, `sources_active`, `source_breakdown_json`, `notes`

### 6. Source Staleness Confirmed (Recurring)
- `cslb_contractors`: frozen since **2026-08-19** (all loaded in 4-min window)
- `health-scout`: frozen since **2026-08-28** (all loaded in 10-min window)
- `lslbc_la_contractors`: no new records since ID >= 240494000
- **Pattern:** Same 8+ sources at 0% yield on Sep 18 AND Sep 20 — systemic, not transient
- **Action required:** Suspend dead sources, rebuild/refersh source pipelines

### 6. Script Version Drift (Three Versions)
| Version | Path | JUNK_DOMAINS | Key Functions | Status |
|---------|------|--------------|---------------|--------|
| gotbackup | `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py` | 67 | MISSING: `name_email_match()`, `NICKNAMES`, blocklist | Stale backup |
| workspace | `/home/agents/workspace/cycle1177_find_apply.py` | 87+ | HAS: `name_email_match()`, `NICKNAMES`, blocklist | **Active cron target** |
| workspace/scripts | `/home/agents/workspace/scripts/cycle1177_find_apply.py` | 67 | Missing blocklist | Older than workspace |

**Sync required:** The workspace version is canonical and should be the single source of truth. The other two copies should be removed or symlinked.

---

## Actions Taken This Session

1. **SBOS intake logged** (goal #2172, task #15634) with full findings
2. **second_brain entry created** (`cycle1177-source-collapse-recurring`, pipeline_state, expires 2026-10-04)
3. **Skill patched** — corrected cron target attribution, added cron cadence check, corrected syntax error claim, added database target
4. **Recommendations surfaced to Brian:** suspend dead sources, align cron cadence, create tracking table, sync script versions

---

## References

- `cycle1177_DEEP_INVESTIGATION.md` — Sep 18 deep investigation (contains stale syntax error claim)
- `cycle1177_source_collapse.md` — Sep 18 source quality classification
- `cron/jobs.json` — actual cron config showing workspace version as target
- `people_unified` DB — actual lead data store
- `ast.parse()` output — definitive syntax validation

---

*This reference file documents session-specific findings that correct stale claims in the skill and add new operational patterns. The main SKILL.md has been patched with the critical corrections.*