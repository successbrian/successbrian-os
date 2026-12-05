---
name: vp-operations
description: Use when interpreting huddle agendas or coordinating VPs.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# VP Operations

## When to Use

- Interpreting empty or populated huddle agendas
- Understanding VP huddle minimum requirements
- Troubleshooting huddle coordination issues
- Verifying the health of the agent coordination system
- Learning how agenda generation triggers work

## Key Concepts

### Huddle Agenda Generation

The daily huddle agenda is generated based on three independent triggers:

1. **Minimum Cadence Check**
   - Compares each VP's actual weekly huddle count (from `huddle_sessions`, NOT the dead `vp_huddle_minimums.huddles_this_week` column) against `vp_huddle_minimums.min_huddles_per_week`
   - Any VP below threshold gets targeted for a huddle
   - The actual count comes from `get_huddle_counts_this_week()` which `UNION ALL`s `left_agent` + `right_agent` from `huddle_sessions` WHERE `status='completed'` AND `started_at >= DATE_TRUNC('week', NOW())` — it does NOT read `vp_huddle_minimums.huddles_this_week` or `last_huddle_at`, which are dead columns (never written by any script, always 0/NULL)

2. **Stale Request Backlog (discovered Sep 4 2026)**
   - The `huddle_requests` table has NO `resolve` CLI command — `huddle_management.py` exposes `scan`, `request`, `agenda`, `huddle`, `minimums` but NOT `resolve`/`close`.
   - Pending requests older than 48h are invisible to the agenda (by design) but remain `status='pending'` in the DB forever.
   - Observed DB state (Sep 4): 19 total requests, 5 pending, **0 resolved** — no request has ever been marked resolved.
   - 3 of the 5 pending are stale "Unmanaged gateway processes" from Aug 29/31/Sep 2 — the Sep 4 scan confirmed 0 unmanaged processes, so these are effectively resolved but not marked as such.
   - 2 genuine pending items (Aug 16, 18 days old): "Shared campaign infrastructure as ecosystem service" (high) and "Campaign flow logic decisions needed" (high) — these need human decision-making, not agent deliberation.
   - Always check the FULL pending backlog (not just 48h) via `psql ... WHERE status='pending' ORDER BY created_at` — the CLI `agenda` command will NOT show requests older than 48h even if they're genuinely unresolved.

2. **Request-Driven Check**
   - Looks at pending requests from the last 48 hours
   - Groups requests by target_vps array
   - Any VP with 2+ requests targeting them gets prioritized
   - Priority order: critical > high > normal > low

3. **CEO Decision Check**
   - Any pending request with request_type='ceo_decision_needed' triggers a meghan-alpha huddle
   - This is a critical priority override

### When the Agenda is Empty

An empty agenda (just the header with no huddle sections) means:
- ✅ All VPs are meeting/exceeding their minimum weekly huddle requirements
- ❌ No VP has 2+ pending requests in the last 48 hours  
- ❌ No CEO decisions are pending

**Important**: An empty agenda does NOT indicate:
- No issues exist in the ecosystem
- The huddle system is broken
- No work needs to be done

Instead, it indicates:
- The ecosystem is in a healthy, steady state
- No individual issue has reached the threshold to trigger a huddle
- Issues are still being tracked in huddle_requests and will generate agenda items when thresholds are met

## Verification & Troubleshooting

### Commands to Diagnose Agenda State

```bash
# Check VP minimums vs actual huddle counts
python3 huddle_management.py minimums

# Check pending requests (last 48h) - shows what could trigger agendas
psql -h localhost -p 5432 -U successbrian -d ecosystem_central -c "
  SELECT id, source_agent, request_type, title, priority, target_vps, created_at
  FROM public.huddle_requests
  WHERE status = 'pending'
  AND created_at > NOW() - INTERVAL '48 hours'
  ORDER BY 
    CASE priority 
      WHEN 'critical' THEN 1 
      WHEN 'high' THEN 2 
      WHEN 'normal' THEN 3 
      WHEN 'low' THEN 4 
    END,
    created_at DESC
"

# Check recent huddle activity
psql -h localhost -p 5432 -U successbrian -d ecosystem_central -c "
  SELECT 
    hs.id,
    hs.left_agent,
    hs.right_agent,
    hs.focus,
    hs.status,
    hs.started_at,
    hs.ended_at
  FROM public.huddle_sessions hs
  WHERE hs.status = 'completed'
  AND hs.started_at >= DATE_TRUNC('week', NOW())
  ORDER BY hs.started_at DESC
  LIMIT 10
"

# Check all pending requests regardless of age (for long-tracked issues)
psql -h localhost -p 5432 -U successbrian -d ecosystem_central -c "
  SELECT id, source_agent, request_type, title, priority, target_vps, created_at
  FROM public.huddle_requests
  WHERE status = 'pending'
  ORDER BY created_at DESC
  LIMIT 20
"

### Common Scenarios

**Empty agenda + active upgrade potentials**:
- System is healthy but tracking non-critical issues
- Issues haven't reached request threshold (need ≥2 per VP)
- Monitor but no immediate action required

**Empty agenda + 0 upgrade potentials (fully healthy steady state)**:
- All VPs met weekly minimum cadence
- No pending requests within 48h window
- No CEO decisions pending
- This was the observed state on Sep 4, 2026 — the healthiest possible agenda output
- BUT still audit the stale request backlog: `SELECT * FROM huddle_requests WHERE status='pending' ORDER BY created_at` — old pending requests older than 48h are invisible to the agenda but may need manual resolution (see Best Practice #6)

**Non-empty agenda**:
- At least one trigger condition is met
- Review the listed huddles to understand what requires attention
- Follow the huddle process to address the underlying issues

## Related Systems

- **huddle-management-system**: Primary tool for scan/request/agenda/huddle operations
- **ecosystem_central database**: Stores all huddle-related data
- **A2A hub**: Used for cross-agent communication during huddles
- **Individual agent profiles**: Where huddle learnings are stored in MEMORY.md

## Best Practices

1. **Don't misinterpret empty agendas**: They indicate stability, not problems
2. **Check the minimums first**: Use `huddle_management.py minimums` to see VP cadence status
3. **Look at request thresholds**: Remember the ≥2 requests per VP rule for request-driven agendas
4. **Verify with database**: When in doubt, check the underlying tables directly
5. **Track long-running issues**: Even if they don't trigger agendas, check for requests open >48h
6. **Audit for stale pending requests**: Run `psql ... WHERE status='pending' ORDER BY created_at` — the CLI has no `resolve` command, so stale requests linger forever unless manually UPDATED to `resolved` via direct SQL. Check for old `pending` rows that should have been closed (e.g. "Unmanaged gateway processes" after a clean scan confirms 0 orphans).
7. **Distinguish live vs dead columns in `vp_huddle_minimums`**: Only `vp_agent`, `min_huddles_per_week`, `min_huddles_per_day`, `requires_ceo_presence` are live; `huddles_this_week` and `last_huddle_at` are dead (always 0/NULL). Cadence is measured from `huddle_sessions`, not these dead columns.

## Integration with Other Systems

- Updates agent MEMORY.md files with huddle learnings
- Posts summaries to the knowledge_bridge
- Generates agent_dreams for subconscious processing
- Detects need for follow-up huddles
- Identifies ecosystem service opportunities from multi-agent requests

## Typical Workflow

1. **Daily**: Run agenda generation to see if huddles are needed
2. **As needed**: Run scans to identify new upgrade potentials
3. **When agenda populated**: Execute the scheduled huddles
4. **Post-huddle**: Verify learnings were stored and follow-ups created
5. **Ongoing**: Monitor request thresholds and VP cadence metrics