---
name: huddle-scan-verification
description: Verify huddle scan results for stale items.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Scan Verification

## When to Use

- After running `huddle_management.py scan` — verify the result is real, not a silent filter failure
- After running `huddle_management.py agenda` — if empty, confirm it SHOULD be empty before accepting it
- Weekly backlog sweep of all pending requests regardless of age

## The Core Problem

The huddle management system has multiple filter windows that can silently hide real issues:

1. **48-hour visibility window**: `get_pending_requests(since_hours=48)` drops requests older than 48h from the daily agenda. High-priority items (ecosystem_service_proposal, cross_agent_issue) that survive 48h become permanently invisible until manually re-created or resolved.
2. **2-VP threshold**: `determine_todays_huddle_targets()` requires ≥2 pending requests per VP to trigger a huddle from pending alone. A single high-priority request targeting 6 VPs but with no other requests targeting those same VPs still won't trigger.
3. **Minimum cadence dominance**: If all VPs meet weekly minimums, the agenda returns empty even with stale pending requests — the function returns early.

## Scan Execution Protocol

When running `python3 huddle_management.py scan --interval N --iterations M`:

1. **Before scan**: List ALL pending requests and their ages. Cross-reference current system state — if the scan checks something (disk, A2A hub, gateways) that already has a pending request, that request should be resolved if the check passes.
2. **After scan**: Compare new upgrade potentials found vs pending requests of same type. If 0 found but `upgrade_potential` requests are still pending, verify the issue is truly resolved or escalate the request.
3. **Save report**: Write full output to `/tmp/huddle_scan_YYYYMMDD_HHMM.txt` including scan results, agenda state, pending request inventory, and recommended actions.

Session-specific scan reports are stored in `references/` — see `scan-cycle-2026-09-18-0810.txt` and `2026-09-18-scan-verification.md` for Sep 18 2026 data.

## Agenda Verification Checklist

If `python3 huddle_management.py agenda --date YYYY-MM-DD` returns empty:

- [ ] Run `python3 huddle_management.py minimums` — confirm all VPs truly meet weekly minimums
- [ ] Query ALL pending requests directly from Postgres regardless of age:
  ```sql
  SELECT id, source_agent, request_type, title, priority, target_vps, created_at
  FROM public.huddle_requests WHERE status='pending' ORDER BY created_at DESC;
  ```
- [ ] Check if any pending request is >48h old — these are invisible to the agenda (pitfall: stale requests go blind)
- [ ] Check if any resolved/stale issue has a still-pending request (e.g. A2A hub health restored but "A2A hub unhealthy" request still pending)
- [ ] Verify no CEO decisions are pending (separate check: `request_type='ceo_decision_needed'`)

## Common Empty-Agenda Causes (in order of likelihood)

1. **All minimums met + <2 pending per VP** — agenda legitimately empty (most common)
2. **Stale pending requests >48h old** — requests exist but are filtered out
3. **Resolved issues with lingering pending requests** — issue fixed, request not updated
4. **Wrong database connection** — script can't reach `ecosystem_central` Postgres
5. **Resolved-but-pending (CONFIRMED SEP 18 2026)** — The scanner detects when a condition it checks has been fixed (e.g. A2A hub healthy) but does NOT update the corresponding `huddle_requests` row to `status='completed'`. Verified across two scan cycles (00:29 and 08:10 Sep 18): request `c4415d4e` "A2A hub unhealthy" remains PENDING despite A2A hub confirmed healthy. VERIFY: after any scan that checks a condition with an existing pending request, manually confirm the request status matches reality. See `references/scan-cycle-2026-09-18-0810.txt` for full Sep 18 data.

## Stale Request Triage

Pending requests older than 48h need manual triage:

- **Issue resolved** → mark `status='completed'`, note resolution
- **Issue still open** → either re-create with fresh timestamp OR escalate to `critical` priority with broad `target_vps` to bypass 2-VP threshold
- **Duplicate** → mark `status='cancelled'` if a newer request covers the same issue

## Weekly Backlog Sweep

Run every ~7 days:

1. Query all pending requests regardless of age
2. For each: determine if issue is still real or resolved
3. Re-create stale but real issues with fresh timestamps, OR resolve them
4. Save sweep results to SBOS

## Verification

After any scan/agenda run, confirm:
- Report saved to `/tmp/huddle_scan_YYYYMMDD_HHMM.txt`
- Pending request count matches expectation
- No high-priority requests are >48h old without an escalation note
- Any "resolved issue + pending request" mismatches are flagged
