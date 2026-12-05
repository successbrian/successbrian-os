# Huddle Management System — Critical Findings (Aug 28, 2026)

**Source:** Altair cron job running Huddle Management System scan + agenda generation + deep diagnostic.

## Executive Summary

The Huddle Management System is **running but not functioning** — it satisfies cadence metrics while the actual decision-making pipeline is broken at extraction (TUI parsing) and prioritization (48h window) layers.

**Resolution velocity = 0/week.** Two HIGH-priority requests from Aug 16 (282h old) have seen zero progress despite daily huddles executing.

---

## Critical Issues Found

### 1. Agenda 48h Window Makes Stale High-Priority Requests Permanently Invisible
- `get_pending_requests(since_hours=48)` only shows requests from last 48h
- Two HIGH-priority requests from **Aug 16** (282h / 11.75 days old):
  - `ecosystem_service_proposal` (altair) — Shared campaign infrastructure as ecosystem service
  - `cross_agent_issue` (trafficstreemz) — Campaign flow logic decisions needed
- Both `priority=high`, both `status=pending`, **never appear in any daily agenda**
- Once a request ages past 48h, it drops off the agenda FOREVER until resolved

### 2. Zero Agreements Extracted — TUI Parsing Failure (Pitfall #12 in huddle-management-system)
- `huddle_agreements` table has **0 rows** with `unresolved='false'` ALL-TIME
- `hermes chat -q` emits TUI-formatted stdout (box-drawing art, headers, tool traces, footer)
- Regex `line.startswith("DECISION:")` / `line.startswith("TASK:")` never matches TUI-wrapped lines
- Every huddle yields 0 agreements, 0 tasks, 0 followups, low-value MEMORY.md entries

### 3. Timeout-Empty Huddles Counted as Satisfied (Pitfall #15)
- **Aug 24, 16:00-16:40**: Two huddles (lyra+altair, vera+altair) — **ALL 6 turns returned `[timeout]`**
- Sessions marked `completed` with `rounds_total=3`
- Cadence counting (`get_huddle_counts_this_week`) counts them as met
- **Zero decisions, zero tasks, zero followups** — mechanically complete, substantively empty

### 4. Followups Created But Never Actioned
- **5 pending followups** from Aug 19 (vera huddle) and Aug 24 (dealsdesk huddle)
- Targets: trafficstreemz, lyra, oliabo-lead, real-estate-lead
- `huddle_followups.status='pending'` — no mechanism schedules the follow-up huddles
- `determine_todays_huddle_targets()` doesn't consume followup table

### 5. Recent Huddles Misaligned With Actual Priorities
- Last 10 huddles (Aug 27-28): 6 are `enrichment-specialist` + various VPs, 2 are CEO huddles (meghan-alpha)
- **NONE address the 2 stale high-priority requests**
- `trafficstreemz` has exactly 1 huddle/week (its minimum) but it's with `enrichment-specialist`, not its own `cross_agent_issue` request
- Huddle scheduling prioritizes `minimum_cadence` over `request_driven` for agents at minimum

---

## Root Cause Chain

```
Agenda 48h window (pitfall #10)
    → 12-day-old requests invisible
    → No huddle scheduled for them
    → Huddles run but extract 0 decisions (pitfall #12)
    → Cadence satisfied by timeout-empty sessions (pitfall #15)
    → Followups created but never acted on
    → Resolution velocity = 0
    → Requests age indefinitely
```

---

## Recommended Immediate Actions

1. **Force-huddle the 2 stale requests** — altair + trafficstreemz + dealsdesk + oliabo-lead (minimum) for campaign flow; broader set for ecosystem service proposal.

2. **Fix DECISION:/TASK: extraction** — `run_huddle.py` must switch from `hermes chat -q` (TUI output) to structured/plain mode, or call model API directly.

3. **Add timeout/failure detection to cadence** — Don't count `completed` sessions where `huddle_messages.content` contains `[timeout]`, `[huddle-turn-blocked`, or `Initializing agent...`.

4. **Process the 5 pending followups** — Extend `determine_todays_huddle_targets()` to include `followup` trigger reason.

5. **Add "stale pending requests" section to agenda** — Show requests >48h old with `priority IN ('high','critical')`, or widen agenda window to 7d for high-priority only.

6. **Weight `request_driven` above `minimum_cadence`** when agent is already at/above minimum.

---

## Diagnostic Queries Used

```sql
-- Stuck active sessions (pitfall #11)
SELECT id, started_at, rounds_total, left_agent, right_agent, focus
FROM huddle_sessions WHERE status='active' ORDER BY started_at DESC;

-- Huddle counts this week (union left+right, pitfall #13)
SELECT agent, COUNT(*) FROM (
  SELECT left_agent as agent FROM huddle_sessions WHERE status='completed' AND started_at >= week_start
  UNION ALL
  SELECT right_agent FROM huddle_sessions WHERE status='completed' AND started_at >= week_start
) combined GROUP BY agent;

-- Pending requests with age
SELECT id, source_agent, request_type, title, priority, created_at,
       EXTRACT(EPOCH FROM (NOW() - created_at))/3600 as age_hours
FROM huddle_requests WHERE status='pending' ORDER BY created_at DESC;

-- Timeout/empty messages (pitfall #15)
SELECT id, session_id, content, agent, spoken_at
FROM huddle_messages
WHERE content LIKE '%timeout%' OR content LIKE '%Initializing agent%' OR content LIKE '%huddle-turn-blocked%'
ORDER BY spoken_at DESC;

-- Pending followups
SELECT id, source_huddle_id, followup_with_agent, reason, status, created_at
FROM huddle_followups WHERE status='pending' ORDER BY created_at DESC;

-- Agreements (all-time)
SELECT session_id, topic, agreement, agreed_by, decided_at
FROM huddle_agreements WHERE unresolved = 'false' ORDER BY decided_at DESC;
```

---

## Related Skills & Files

- `huddle-management-system` skill (user-owned, in active profile) — contains pitfalls #1-15
- `ecosystem-orchestration` skill — covers "huddle risk scanning" and "post-huddle verification"
- `huddle-deliberation` skill — VP deliberation with DB persistence
- `huddle-system` skill — Simple VP huddle system with agent picker

---

## Action Items for Brian

1. **Adopt huddle-management-system skill** for curator management: `hermes curator adopt huddle-management-system`
2. **Prioritize TUI parsing fix** — blocks all decision extraction
3. **Decide agenda window strategy** — 48h blind spot is a design decision, not a bug
4. **Review autonomous huddle executor alignment** — it runs enrichment-specialist huddles but misses priority requests