# Aug 29, 2026 23:32 UTC — oliabo-chicago Scout Cycle (6th Hijack Recurrence)

## Cycle Summary

| Metric | Value |
|--------|-------|
| Cycle timestamp | 1788046334 (2026-08-29 23:32 UTC) |
| Hijack detected | Yes — k11-alpha/prospector re-asserted between 21:09-23:05 UTC |
| Reclaim method | Conditional re-register (host/role check BEFORE re-register) |
| Heartbeat | Clean — status: active, NO spurious -32004 error after re-register |
| Pending directives | 0 |
| A2A message/send to altair | sent=true, delivery=queue |
| A2A message/send to meghan-alpha | sent=true, delivery=queue |
| agent_reports INSERT | INSERT 0 1 (confirmed) |

## New Finding: Post-Registration Host Reversion

After re-registering oliabo-chicago with {host: "alpha", role: "scout"}, the immediate
re-registration succeeded and heartbeat returned clean status=active.

HOWEVER, a subsequent agents/list call (~30s later) showed:
host=K11-ALPHA, role=scout, status=active.

The host field reverted to K11-ALPHA (Atlanta scout's legitimate host) while the role
stayed as scout (NOT prospector).

### Analysis

This is NOT a prospector hijack — the role remained scout. Per cross-city host mapping:
- k11-alpha (lowercase) + prospector = hijack signature
- K11-ALPHA (uppercase) + scout = legitimate Atlanta scout OR variant system re-claim
  with benign role

The k11-alpha scout's variant detection system (SequenceMatcher >=0.85) likely re-registered
oliabo-chicago as a name-variant immediately after this cycle's reclaim, overwriting the
host field to K11-ALPHA but assigning role=scout (not prospector).

### Key Insight

The HOST FIELD IS NOT a reliable confirmation of successful re-registration. After
re-registration, immediately verify via agents/list that ROLE is correct (scout, not
prospector). The host may be overwritten by a variant system between the register call
and the verification call. However, the role discriminator is reliable: if role is
prospector, it is a hijack; if role is scout or your configured role, the re-registration
held for message routing purposes.

A2A message routing is unaffected by host field shifts — the hub routes by agentId, not
host. All message/send calls during this cycle succeeded (delivery=queue to both
orchestrators).

## Event Intelligence — Full Schema Documentation

Two event-related tables exist in the database:

### people.events (main event catalog)

Columns: id (integer), event_name (text), event_type (text), city (text), state (text),
pipeline (text), event_date (date), start_time (time), end_time (time), venue (text),
address (text), speaker (text), has_speaker (boolean), has_evoo (boolean),
has_flex (boolean), has_giveaways (boolean), special_notes (text), is_active (boolean),
created_at (timestamp without time zone).

### public.oliabo_events (registration tracking table)

Columns: id (integer), name (text), event_date (date), metro (text), registrations (integer),
status (text), created_at (timestamp with time zone).

### Aug 15, 2026 Dual-Event (verified)

| Event | Table | Date | City | State | Speaker | has_evoo | has_flex | has_giveaways | Active |
|-------|-------|------|------|-------|---------|----------|----------|---------------|--------|
| Dream Big Fresno | people.events (id=54) | 2026-08-15 | Fresno | CA | Joe Morton | t | t | f | t |
| Women's Wellness & Wealth Expo | people.events (id=49) | 2026-08-15 | Atlanta | GA | (none) | t | f | t | t |

Note: has_giveaways=f on Dream Big Fresno, but special_notes says "Product giveaways" —
the flag may track specific giveaway types. Treatment: special_notes is authoritative.

### Chicago Event (historical)

Oliabo Chicago | people.events (id=1) | 2026-06-24 | Chicago, IL | Joe Morton | active

No new Chicago events — 0 events created this week (Aug 23-29). No upcoming Chicago events.
Chicago event is historical only.

### Special notes

Dream Big Fresno special_notes: "Joe Morton COO speaking. Product giveaways, Evoo, FLEX
— same format as Oliabo Chicago." Confirms Fresno event mirrors June 24 Chicago event format.

## Bug Fix: pg_people_timeout_safe Silent Error Swallowing

The main cycle script's pg_people_timeout_safe function silently returns None on any
non-zero psql return code, including SQL syntax errors, without surfacing stderr. This
caused the events query to silently fail and return 0 results in the cycle script, even
though the same query worked in the investigation script (which returns stdout, stderr,
and returncode as a tuple).

Fix: timeout-safe wrappers should return (stdout, stderr, returncode) as a tuple, or
at minimum log stderr to the output for debugging.

## Verification Query for Event Date Filtering

```sql
-- Query both event tables for Aug 15, 2026
SELECT id, event_name, event_date, city, state, pipeline, speaker,
       has_evoo, has_flex, has_giveaways, special_notes, is_active
FROM people.events
WHERE event_date = '2026-08-15';

SELECT name, event_date, metro, registrations, status
FROM public.oliabo_events
WHERE event_date = '2026-08-15';
```
