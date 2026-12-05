---
name: gotbackup-lead-discovery
title: Got Backup Lead Discovery
description: Query DB and add leads to list every 15-min cycle.
version: 1.0.0
author: Brian
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Got Backup Lead Discovery

**Trigger:** Every 15-minute heartbeat cycle. Run when the Got Backup all-arounder agent needs to find and add new prospects to the lead list.

**Purpose:** Query the `people_unified.people` PostgreSQL table for prospects in target professions, verify they have valid emails, and append them to `/home/successbrian/gotbackup-agent-output/leads-found.md` in the canonical heartbeat format.

**Target Professions (ILIKE patterns):**
- Real estate: `real estate%`, `realtor%`, `property%`, `broker%`
- Nursing/nurse practitioners: `nurse%`, `nurse practitioner%`, `registered nurse%`, `licensed vocational nurse%`
- Teachers/educators: `teacher%`, `professor%`, `educator%`, `instructor%`, `school%`, `staff%`
- Pastors/ministry: `pastor%`, `minister%`, `priest%`, `rabbi%`, `imam%`, `counselor, pastoral%`
- Small business owners/entrepreneurs: `small business%`, `entrepreneur%`, `owner%`, `proprietor%`, `founder%`, `gym owner%`, `massage therapist%`, `wellness business%`, `chiropractor%`, `massage business%`

**DB Query Pattern (PostgreSQL):**
```sql
SELECT 
    p.id,
    p.first_name || ' ' || p.last_name as full_name,
    p.primary_email as email,
    p.city,
    p.state,
    p.country,
    p.occupation,
    p.source,
    p.created_date
FROM people_unified.people.people p
WHERE p.occupation ILIKE ANY(ARRAY['%real estate%', '%nurse%', '%teacher%', '%pastor%', '%small business%', '%entrepreneur%'])
AND p.primary_email IS NOT NULL
AND p.primary_email != ''
AND p.id NOT IN (
    SELECT DISTINCT id 
    FROM people_unified.public.lead 
    WHERE source LIKE '%gotbackup%' OR source LIKE '%Got Backup%'
)
ORDER BY p.created_date DESC
LIMIT 10;
```

## ⚠️ EMAIL CAPTURE IS THE #1 BLOCKER (Sep 18 2026)
- **Email capture COMPLETELY BROKEN**: Cycle #1178 processed 661 leads, only 6 verified (0.9%). 0/60 mastodon leads have emails. 8 funnels show 0 leads_captured.
- **Root cause**: `SQL_FREE_EMAIL_FILTER` was EMPTY in cron script (three-version fragmentation — workspace vs gotbackup vs workspace/scripts). Always verify SQL filter in ALL script locations before diagnosing source quality. (Cycle #1177 confirmed: empty filter = 0 leads from 758 candidates; 5,188 viable records in DB.)
- **When cycle returns 0/0 across ALL sources**: Check SQL_FREE_EMAIL_FILTER FIRST. Empty filter is #1 systemic cause. **But non-empty ≠ correct** (Sep 18 Run 2: filter PRESENT and non-empty, yet 0/422 verified — filter only blocked `.com` free email, letting `.net/.org/.edu` employer/join-error domains through). See `references/cycle1177-results-0918-run2.md` and pitfall "Filter present ≠ filter correct" below.
- **Email capture is upstream of enrichment**: Enrichment pipeline can be 100% healthy (it is: 46/46 services) while email capture is 0%. Fix email capture integration, not enrichment.
- **Same-day quality collapse**: Cycle #1177 Sep 18 produced 6/673 (0.9%) at 00:40 then 0/422 (0.0%) at 19:45 — even cslb_contractors and health-scout (the only sources that ever passed) went to zero. Data quality can deteriorate within hours, not days. If a source passed yesterday but 0 today, do NOT assume exhaustion — assume contamination spike. See `references/cycle1177-results-0918-run2.md`.

## Multi-Table Query Strategy
Different lead sources populate different tables with varying schemas. A robust lead discovery process checks multiple tables:
- oliabo_leads: Contains city, location_state, source, notes fields (general leads)
- oliabo_edina_leads: Contains first_name, last_name, role, organization, source_group fields (Edina-specific)
- people.people: Contains first_name, last_name, occupation, source, primary_email fields (comprehensive people data)

When querying, adapt your SQL to each table's schema:
-- Example for oliabo_leads:
SELECT id, full_name, email, city, location_state, source, notes 
FROM oliabo_leads 
WHERE notes ILIKE '%nurse%' OR notes ILIKE '%real estate%' ...

-- Example for oliabo_edina_leads (requires email extraction from notes):
SELECT 
    id,
    first_name || ' ' || last_name as full_name,
    role,
    organization,
    -- Extract the first email-like pattern from notes field
    regexp_replace(notes, '.*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}).*', '\\1') as email
FROM oliabo_edina_leads
WHERE role ILIKE '%nurse%' OR role ILIKE '%real estate%' 
  OR role ILIKE '%teacher%' OR role ILIKE '%pastor%' 
  OR role ILIKE '%small business%' OR role ILIKE '%entrepreneur%'
  AND notes ~* '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}'

-- Example for people.people:
SELECT id, first_name || ' ' || last_name as full_name, occupation, primary_email as email, city, state
FROM people.people
WHERE occupation ILIKE '%nurse%' OR occupation ILIKE '%real estate%' ...

Always verify which table contains the most recent and complete data for your target professions.

## Lead Deduplication
Before adding any lead to leads-found.md:
1. Extract the lead ID from your query results
2. Check if that ID already appears in leads-found.md using: grep -q "ID_NUMBER" leads-found.md
3. Also check the people.lead table for existing Got Backup tags
4. Only proceed with formatting and adding if the ID is not found in either location
This prevents duplicate entries when the same lead appears in multiple source tables or across cycles

## Data Cleaning
Some fields in the database may contain unexpected characters that can break formatting:
- Text fields may contain trailing dollar signs ($) or other special characters
- Always sanitize output data before formatting for the leads file
- Use commands like `sed 's/\\$$//'` to remove trailing dollar signs
- Trim whitespace with `sed 's/^ *//;s/ *$//'` or similar
- Verify email addresses contain '@' symbol before considering them valid
- When extracting email from text fields (e.g., oliabo_edina_leads.notes), use regex pattern matching to isolate the email address before validation

**Lead Format for leads-found.md:**
```
|||||||| <ID> | **<Name>** | <Profession> | <Location>, <State> | <Value proposition sentence. Why Got Backup fits them.> | people_unified.people.people / <source> | <email> ||
```

**Each cycle should add 5-10 new prospects.** Prioritize recent entries (ORDER BY created_date DESC). Skip anyone already in leads-found.md or already tagged as a Got Backup lead in the `people.lead` table.

**Verification (do NOT contact):** Research only. Confirm:
- Person exists in `people_unified.people`
- Has a non-null, non-empty primary_email
- Occupation matches one of the target professions
- Not already in the lead list

**Output file:** `/home/successbrian/gotbackup-agent-output/leads-found.md`

**Pitfalls to avoid:**
- Duplicate entries: Always check `people.lead` table and existing leads-found.md before adding
- Missing emails: Filter out anyone with NULL or empty primary_email
- Email extraction: When querying tables without dedicated email columns (like oliabo_edina_leads), use regex to extract email from notes fields and verify the result contains '@'
- Stale source tracking: Use the actual source column from people.people, not guessed categories
- Wrong occupation patterns: Test ILIKE patterns against the DB first; occupation values vary (e.g., "Nurse Practitioner" vs "Registered Nurse" vs "Nurse Anesthetist")
- Background command errors: When using `terminal(background=true)`, always pair with `notify_on_complete=true` for bounded tasks, or use `process(action='poll')` to verify completion
- Data cleaning: Some fields in the database may contain unexpected characters (like dollar signs). Always sanitize output data before formatting for the leads file.
- **SOURCE FREEZE + OVER-AGGRESSIVE GATES** (Sep 20 2026): When a cycle returns 0/0 AND the SQL filter is confirmed correct across all script copies, check per-source `created_date` in the cycle window — 8/11 sources had 0 records created since Aug 19 (source freeze). BUT also verify quality gates aren't over-aggressive: JUNK_DOMAINS now 100+ entries blocking legitimate ISP emails (att.net, sbcglobal.net, bellsouth.net), and `isdigit()` at line 237 blocks .gov emails with numeric local parts BEFORE the name-fragment exception at line 264 can rescue them. Both conditions can coexist: stale data + over-aggressive filters = guaranteed 0/0 even on fresh data. See `references/cycle1177-source-freeze-sep20.md`.
- **Post-cycle source health check**: After every cycle, calculate per-source pass rate. A healthy overall yield can mask all-dead sources. See `references/cycle1177-source-quality-analysis.md`.
- **FILTER PRESENT ≠ FILTER CORRECT**: A non-empty SQL filter is NOT necessarily correct. Cycle #1177 Sep 18 Run 2 had `SQL_FREE_EMAIL_FILTER` populated in all script copies — it correctly excluded `.com` free email domains — yet ALL 422 candidates still failed Python verification. Root cause: the filter only blocked `.com` free email, letting `.net/.org/.edu` employer/join-error domains (e.g., @dfps.texas.gov, @chase.com, @sbcglobal.net on individual records) pass SQL and fail Python. When diagnosing 0/0 results, verify the filter BLOCKS the right domains, not just that it's non-empty. Check both `SQL_FREE_EMAIL_FILTER` (SQL layer) AND `FREE_EMAIL_RE`/`JUNK_DOMAINS` (Python layer) for coverage gaps. See `references/cycle1177-results-0918-run2.md`.
- **PERMANENT SOURCE DEATH vs PAUSE**: Some sources are not "paused" — they are permanently dead and must be REPLACED, not resumed. Distinguish: (1) **Pause**: temporarily blocked due to filter issues, data gaps, or transient quality dips — resume after investigation. (2) **Replace**: source structurally cannot produce viable leads (e.g., six_state_scraper scrapes municipal/government contact pages, not individuals; fastexpert_realtor has 100% duplicate records from upstream). Signs of permanent death: 0% pass rate across MULTIPLE consecutive runs from different angles, source scraping non-person entities (roles, organizations, contact pages), or 100% duplicate upstream data. Do NOT waste cycles pausing and resuming a dead source — replace it. See `references/cycle1177-results-0918-run2.md` for source death classification.
- **Email formats vary**: some records may have emails in notes without labels (e.g., 'user@domain.com'), others with 'Email: ' or 'email: ' prefixes, and some have multiple emails. Use a robust regex to extract the first valid email.
- **SCRIPT DIVERGENCE — CRITICAL**: Cycle scripts exist in TWO locations: `/home/agents/workspace/cycle{N}_find_apply.py` (what cron executes) and `/home/successbrian/gotbackup-agent-output/cycle{N}_find_apply.py` (analysis/verification copy). These can diverge — fixes may only be in one. When diagnosing a zero-result cycle, ALWAYS check `SQL_FREE_EMAIL_FILTER` in BOTH files. If one has an empty string and the other has the production regex, that's the root cause. (Cycle #1177 Sep 16 2026: workspace version had `SQL_FREE_EMAIL_FILTER = ''`, gotbackup version had the regex — cron ran the broken one. 5,188 viable records were in DB but 0 were returned. Cycle #1177 itself subsequently RAN SUCCESSFULLY after the fix — produced 10 verified leads, 424 total — confirming the SQL filter was the sole root cause. See `references/cycle1177-results.md` for the successful run and `references/cycle1177-failure-analysis.md` for the failure analysis.)
- **ASYMMETRIC FILTER UPDATES**: After fixing a shared filter (e.g., empty SQL_FREE_EMAIL_FILTER), subsequent blocklist additions may land in only ONE script copy. Cycle #1178 (Sep 18): workspace version added `ymail` and `charter.net` blocks (per cycle1178_run.log note "charter.net should be added"), but gotbackup version retained the original filter without them. When verifying filter parity, compare the FULL regex content — not just that both are non-empty. Any email blocklist update must be applied to ALL script copies simultaneously. See `references/cycle1178-filter-divergence.md`.
- **ZERO-RESULT RECOVERY RULE**: When a cycle returns 0/0 across ALL sources simultaneously, check `SQL_FREE_EMAIL_FILTER` FIRST before analyzing individual source quality. Empty filter is the #1 systemic cause. Verify the fix in BOTH script locations AND in the cron prompt field (which may point to a different script than workdir suggests). Do not assume data exhaustion. **Validated by Cycle #1177 (Sep 15→17)**: Sep 15 produced 0/848 (empty filter), Sep 16 Run 1 produced 10/334 (3.0%), Run 2 produced 10/404 (2.5%), Sep 17 produced 9/558 (1.6%) — confirming the filter fix restored flow and the recovery pattern works. The absolute lead count stabilized at ~9-10 but yield declined (see `references/cycle1177-post-fix-quality.md`). **AFTER FILTER IS CONFIRMED CORRECT**: If the SQL filter is verified identical across all script copies AND records exist in the DB for the target sources, check for SOURCE FREEZE — query `created_date` per source in the cycle window. If ALL sources show 0 records created in the window, the cycle has no data to process. See `references/cycle1177-deep-analysis-zero-prospect.md`.
- **CRON PROMPT OVERRIDE**: The cron job's `prompt` field can point to a different script than the `workdir` suggests. When a cycle returns 0 leads, check the cron job config (`jobs.json`) — the `prompt` field determines what actually executes. In Cycle #1177, workdir was `/home/successbrian/gotbackup-agent-output` but prompt said `python3 /home/agents/workspace/cycle1177_find_apply.py` — the workspace version with the EMPTY filter. See `references/cycle1177-cron-diagnostic.md` for full diagnostic pattern.
- **Three-version fragmentation**: When 3+ copies of a cycle script exist (workspace root, workspace/scripts, gotbackup-agent-output), each can have different `SQL_FREE_EMAIL_FILTER` values. They can silently diverge. See `references/cycle1177-cron-diagnostic.md` for the Cycle #1177 evidence.
- **SOURCE FREEZE** (Sep 19 2026): When a cycle returns 0/0 AND the SQL filter is confirmed correct across all script copies, check per-source `created_date` in the cycle window. Cycle #1177 Sep 19: ALL 11 sources had 0 records created Sep 16-19 (most recent data from Aug 19 or earlier). This is a source freeze — no amount of filter fixing will help. Query: `SELECT source, COUNT(*) FILTER (WHERE created_date >= 'CYCLE_START' AND created_date < 'CYCLE_END'), MIN(created_date), MAX(created_date) FROM people.people WHERE source IN (...) GROUP BY source`. If all sources show 0 in-window, the cycle has no data. See `references/cycle1177-deep-analysis-zero-prospect.md`.

Session-specific references: See `references/source-remediation-decision.md` for the source pause/redirect framework (activated when >50% sources have <5% pass rate). See `references/gotbackup-cycle-1119-notes.md` for this session's harvest results and exhaustion observations. See `references/gotbackup-cycle-1121-notes.md` for detailed issue resolution and learnings from cycle #1121. See `references/gotbackup-cycle-1122-notes.md` for multi-table querying strategy and data sanitization learnings from cycle #1122. See `references/gotbackup-cycle-1123-notes.md` for cycle #1123 learnings and results. See `references/cycle1157-learnings.md` for the latest production pattern (Cycle #1157): consolidated `cycle{N}_find_apply.py` script with PER_SOURCE_CAP=3, direct DB querying, and inline email/name filtering. See `references/cycle1177-failure-analysis.md` for Cycle #1177 zero-prospect root cause analysis (SCRIPT DIVERGENCE between workspace and gotbackup-agent-output script locations). See `references/cycle1177-deep-analysis-zero-prospect.md` for Cycle #1177 Sep 19 zero-prospect deep analysis (source freeze confirmation, SQL filter parity check, false rejection quantification). See `references/cycle1177-results.md` for Cycle #1177 (Sep 16) final results: 10 new leads, 424 total, pass rate by source, email quality analysis. See `references/cycle1177-cron-diagnostic.md` for CRON PROMPT OVERRIDE diagnostic (cron executes workspace script, NOT gotbackup-agent-output script). See `references/cycle1177-results-0917.md` for Cycle #1177 (Sep 17) final results: 9 verified leads from 558 candidates (1.6% yield) — note: this differs from the Sep 16 runs (10 leads) due to rolling LIMIT window variance; yield declined 3.0%→2.5%→1.6% across consecutive runs. See `references/cycle1177-results-0918.md` for Cycle #1177 (Sep 18 Run 4) results: 1 verified lead from 750 candidates (0.13%). See `references/cycle1177-results-0918-run2.md` for Cycle #1177 (Sep 18 Run 2) results: 0 verified leads from 422 candidates (0.0%) — CRITICAL: filter present ≠ filter correct; source permanent death analysis; multi-run quality collapse. See `references/cycle1177-source-freeze-sep20.md` for Cycle #1177 (Sep 20) findings: SOURCE FREEZE confirmed (8/11 sources no new data since Aug 19) + over-aggressive quality gates (isdigit() blocking .gov numeric locals, JUNK_DOMAINS blocking legitimate ISP emails). New cycle notes should be added to `references/` as they occur.

## Current Production Pattern (Cycle #1157+)

The consolidated `cycle{N}_find_apply.py` script is the current production approach — it queries `people_unified.people.people` directly via psql, applies all email/name/placeholder filtering inline, enforces PER_SOURCE_CAP=3, and appends to leads-found.md with atomic file writes and post-write verification. The older `append_leads.py` + `leads_*.json` file pattern is superseded.

Key improvements:
- PER_SOURCE_CAP reduced from 5 to 3 for better profession spread as sources exhaust
- Direct querying of people_unified.people eliminates multi-table complexity
- Inline filtering for emails, names, and placeholders
- Atomic file updates with file locking
- Post-write verification for integrity

**This Session's Enhancements (Cycle #1119):**
- Verified leads-found.md for duplicate IDs before adding new entries (checked 151 existing + 10 new = 161 total)
- Confirmed email validation: filter out records where primary_email !~ '%@%' pattern in addition to NULL/empty check
- DB query refined: added explicit filtering for sub-types within professions (e.g., "Nurse Practitioner" vs "Registered Nurse" vs "Licensed Practical Nurse")
- Cross-referenced both people.lead table AND leads-found.md file for duplicate detection
- Cycle count verification: generation line should match actual lead entry count in the file

**Session #1121 Learnings:**
- Fixed database connection: Use `people_unified` database explicitly in psql commands
- Corrected schema references: Use `people_unified.people.people` and `people_unified.public.lead` for table references
- Fixed column name: Subquery uses `id` not `lead_id` in the lead table
- Added robust ID parsing: Strip non-digit characters from ID fields before conversion
- Added data cleaning: Remove trailing dollar signs and whitespace from text fields before formatting
- Improved summary line parsing: Handle variations in the generation line format