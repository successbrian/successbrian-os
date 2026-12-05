# Watch window + the closed loop (detect-vs-fix gap)

A fix is not "resolved" until it survives a WATCH WINDOW with no recurrence. This is distinct from
the I-0NN ticket log (`altair.issues` in `ecosystem_central`) — there is a SECOND issue log:
`public.issues` in the `altair` DATABASE.

## `public.issues` (altair DB) schema — extended Sep 2026

Base: integer `id`, `domain`, `severity` (critical/high/medium/low), `status`
(open/in_progress/resolved/wont_fix), `discovered_at`, `resolved_at`, `resolution_notes`,
`related_event_ids`.

Added for verify-it-stayed-fixed:
- `last_seen_at`, `recurrence_count`, `watch_until` (fix date + 28d), `fix_ref`
- `status` extended with: `fixed`, `watching`, `reopened`

Lifecycle: open → in_progress → fixed → **watching** (watch_until = fixed_at + 28d) → resolved
(survived the window) OR reopened (recurred; bump recurrence_count, escalate).

## The detect-vs-fix gap (why bugs survive weeks)

Agents DETECT problems and write them to `agent_dreams` — a WRITE-ONLY log — with root cause +
fix recommendations. But nothing READS those recommendations and ACTS. Result: the same bug gets
detected nightly and never fixed.

Concrete proof: the DealsDesk "market_value fabricated from ask price" bug was detected 5× over
6 weeks (Aug 6/14/24/31, Sep 16), each time with a "kill the default / use real comps"
recommendation, and never fixed until the loop was closed manually (fix the code → log the issue →
watch 28 days → verify).

Lesson: before assuming a bug "was never noticed," search the dream/session history — the detection
is usually there; it's the fix→verify→watch loop that's missing.

## ALTER TABLE requires table OWNERSHIP

Even a DML-granted user (`successbrian`) hits `ERROR: must be owner of table <t>` on
`ALTER TABLE`. Run DDL as the owner: `sudo -u postgres psql -d <db>`.
