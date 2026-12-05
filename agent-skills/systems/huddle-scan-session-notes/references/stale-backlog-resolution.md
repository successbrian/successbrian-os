# Stale Backlog Resolution (Post-Scan Backlog Pattern)

## The Pattern

The scan returns "Found 0 upgrade potentials" (clean scan), but `huddle_requests` contains
older pending requests that are still unresolved. The agenda reports "no huddle targets"
because minimums are met and no VP has ≥2 pending requests — yet real work is sitting in
the backlog. This is NOT a false alarm; it is a structural gap in the scan+agenda cycle.

**Observed:** Sep 16 2026 — scan found 0 issues, but "A2A hub unhealthy" (HIGH, from 04:24,
16h stale) + "Campaign flow logic decisions needed" (HIGH, from Sep 8, 12 days) + "Shared
campaign infrastructure as ecosystem service" (HIGH, from Sep 8, 12 days) were all still
pending. Agenda returned zero targets.

## Why This Happens

1. `determine_todays_huddle_targets()` only triggers huddles for: minimum cadence misses,
   ≥2 pending requests per VP, or CEO decisions. It does NOT trigger on stale single requests.
2. `get_pending_requests(since_hours=48)` hides requests >48h old from the agenda entirely.
3. The scan creates new `upgrade_potential` requests but has NO cleanup/resolve path for
   ANY request type when issues clear.
4. Manual requests (`ecosystem_service_proposal`, `cross_agent_issue`) never auto-refresh.

## Resolution Checklist (when scan is clean but backlog exists)

### Immediate (during scan session)

1. **Query pending requests regardless of age:**
   ```sql
   SELECT id, source_agent, request_type, title, priority, status, created_at, target_vps
   FROM public.huddle_requests
   WHERE status = 'pending'
   ORDER BY created_at ASC;
   ```

2. **Classify each stale request:**
   - **Still valid** → Re-create with fresh `created_at` (manual INSERT) or escalate priority to `critical`
   - **Resolved** → `UPDATE SET status='resolved', resolved_at=NOW()`
   - **Obsolete** → Mark `resolved` with `resolution_notes='obsolete - verified no longer applicable'`

3. **For HIGH/CRITICAL stale requests, escalate immediately:**
   ```sql
   UPDATE public.huddle_requests
   SET priority = 'critical', target_vps = ARRAY['meghan-alpha', 'lyra']
   WHERE status = 'pending' AND priority = 'high' AND created_at < NOW() - INTERVAL '8 hours';
   ```
   This bypasses the "≥2 requests per VP" threshold in `determine_todays_huddle_targets()`.

### After resolving

4. **Broadcast resolution to knowledge_bridge** so other agents know the issue cleared.
5. **Log the resolution pattern** in `second_brain` with tag `huddle-stale-backlog`.

## Preventive Measures

- **Weekly sweep**: Run a cron job every Sunday to sweep for >48h pending requests and
  either resolve or escalate them.
- **Auto-resolve upgrade_potentials**: When the scanner finds 0 upgrade potentials, also
  set any existing `upgrade_potential` requests with `status='pending'` to `resolved`
  (if their specific issue no longer reproduces).
- **Staleness threshold**: Any pending request >12h old at HIGH priority should trigger
  a notification even if it doesn't meet huddle thresholds.

## Reporting Semantics

When the scan is clean (0 upgrade potentials) AND the agenda has no targets BUT stale
backlog exists, do NOT report `[SILENT]`. The backlog is real work. Report:
- Number of stale pending requests and their ages
- Highest priority among them
- Whether any have been pending >24h (escalation threshold)

Only use `[SILENT]` if ALL of: scan clean, agenda empty, AND no pending requests at all.
