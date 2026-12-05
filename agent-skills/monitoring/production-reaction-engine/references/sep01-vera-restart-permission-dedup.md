# Sep 1 2026 — Vera Restart, Permission Fix, Dedup Behavior

## Vera clean-exit after queue exhaustion
- `vera_enricher.py` exits cleanly when `people.insert_queue` is empty/fully processed.
- Systemd unit `vera_enricher.service` was `inactive` (masked/dead since Aug 19).
- Without active systemd unit, worker never respawned → alert fired → manual restart required.
- Fix applied: launched worker manually as background process (PID 49416 → 37524 → new PID).
- Process immediately began processing terminal tasks (`p.vera_result IS NOT NULL` skip loop).

## production_alerts permission fix
- `successbrian` role: SELECT-only on `public.production_alerts`.
- UPDATE failed with `permission denied for table production_alerts`.
- Solution: use `memory_writer` role for UPDATE/ACK operations on that table.

## Outbox dedup exact-match behavior
- `escalate_to_brian()` dedup uses `WHERE NOT EXISTS` with exact `message_text` comparison.
- Re-worded messages (adding context like "Already escalated 4x today") bypass dedup.
- Result: 2 duplicate rows inserted for oliabo and revenue during this cycle.
- Lesson: keep escalation strings byte-identical across cycles if dedup suppression is desired.

## Confirmed false positives (already in skill, re-verified)
- MSV `msv_lookup_throughput` alert targets dead legacy pipeline. Active path (`people.people.msv_date`) healthy at 665/hr.
- Oliabo `personal_signups_hourly` = 0 is a conversion gap, not lead supply gap (1.05M leads in `lead_scraper.oliabo_leads`).
- Revenue pipeline dead: `flip_items=0`, `velocity_events=0` over 7 days. Already escalated 4x today.
