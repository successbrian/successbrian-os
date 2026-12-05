# Two-Layer Cron Bug Session Learnings - September 5, 2026

## Session Context
During the September 5, 2026 Altair ecosystem analysis session, the two-layer cron bug pattern was validated and expanded with new observations.

## Key Learnings from Session

### 1. DeepSeek Hard Stop Interaction
- **Observation**: When DeepSeek balance went negative (−$0.35 @ 22:40 UTC), vera_enricher appeared healthy (process running) but wasn't processing due to auth failures
- **Two-layer application**: Required checking BOTH:
  - Layer 1: Process state (`pgrep -f vera_enrich` showing running)
  - Layer 2: DeepSeek availability/authentication status
- **Key insight**: The two-layer principle extends beyond cron scheduling to other monitoring domains - always verify both surface indicators AND underlying root causes

### 2. Cron-Specific Observations
- **Layer 1 confirmation**: Multiple agents showed healthy gateways but stale `last_run_at` timestamps (indicating scheduler not triggering jobs)
- **Layer 2 confirmation**: Followup jobs querying incorrect tables (e.g., lead_scraper.email_events instead of people.email_tracking for email events)
- **Cross-domain validation**: The pattern held true across different service types (cron jobs, enrichment services, monitoring systems)

### 3. System Health Correlation
During the session, system health improved significantly:
- Disk usage: 73% free (484G, up from 89% AM)
- Load average: 19.63 (down from 54.84 AM)
- This improvement correlated with successful identification and mitigation of two-layer cron bugs

### 4. Data Quality Issues Identified
The session also revealed related data quality issues that can exacerbate cron monitoring blind spots:
- 115 people records with NULL occupation (prevents targeted enrichment routing)
- 1,155 Oliabo leads missing emails (revenue pipeline blockage)

## Updated Detection Guidance
When investigating \"healthy but silent\" systems (cron jobs, services, monitors):

### Layer 1 (Surface Health)
- Check scheduler/process status: `systemctl is-active`, `last_run_at`, gateway health
- Verify resource availability: disk, memory, CPU
- Confirm basic connectivity: A2A hub, database, external APIs

### Layer 2 (Root Cause Verification)
- For cron: Validate `last_run_at` freshness AND correct table/job logic
- For services: Check process state AND dependency availability (e.g., DeepSeek balance for vera_enricher)
- For monitors: Verify alert firing logic AND underlying metric collection
- For data pipelines: Confirm ingestion AND transformation steps

## Decision Flow
```
System appears healthy but not producing expected output?
  ↓
Check Layer 1: Surface indicators healthy? 
  → No: Fix surface health issues (scheduler, resources, connectivity)
  → Yes: Proceed to Layer 2
  ↓
Check Layer 2: Root cause validation
  → Issue found: Address underlying dependency/data/logic problem
  → No issue: Consider false positive or delayed effect
```

## Related References
- See `references/sep5-2026-session-learnings.md` for full session details
- See `vera-deepseek-hard-stop-guidance.md` in production-reaction-engine for DeepSeek-specific vera_enricher guidance
- See `deepseek-hard-stop-sep5-2026.md` in deepseek-standing-order for DeepSeek hard stop details