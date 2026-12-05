# Autonomy & Deep-Work Rules (2026-09-12 session)

Brian gave explicit workflow corrections during the "graph not tree" session. These
are operational preferences, not one-off task notes.

## 1. Brian's todos are GATES, not walls

When an item is "only Brian can do this" (e.g. physically power on a machine, research
a business detail), it must NEVER block autonomous progress. The correct move:

1. Write it down as a Brian todo (successbrian_os.tasks, assigned_to='brian').
2. ASSUME Brian will eventually do it.
3. Keep digging PAST it to find what you can still uncover and wire up.

Brian, verbatim: "now you're giving me to do lists. me not having done an item is just
a 'gate' to the next step. don't let that block you. look past that. assume i will
eventually do all these to do items... keep going deeper."

Anti-pattern: stopping and waiting for Brian to complete a todo before doing anything
else. The fleet-redistribution plan, IP recording, and tracking fix are all things that
can be advanced without the machines being physically on — don't halt on the gate.

## 2. Search our own data FIRST before external research

Brian: "we have gigabytes of data already, we likely have the answer. figure out if we
already know the answer. i authorize you to look and when you question, look and see if
we already know the answer."

Before firing web_search or a delegated research task, query what's already on hand:
- ecosystem_central (graph_nodes, graph_edges, second_brain, tasks, inv_builds)
- people_unified (the 274GB lead database)
- AnythingLLM SQLite (source of truth, not the PG registry)
- existing code (scripts/outreach_sender.py, tracking_service.py, etc.)

The email-tracking root cause (below) was found by reading outreach_sender.py line 324,
NOT by external research. The answer was in our own code the whole time.

## 3. Email open/click tracking — reusable diagnostic (found this session)

Symptom: 1,132 emails sent, 0 opens, 0 clicks, 0 replies, 0 bounces (public.email_recipients).

Root cause found by code inspection:
1. outreach_sender.py line 324 uses `MIMEText(body, "plain")` — plain text, NO HTML,
   so no open-pixel `<img>` can be embedded at all.
2. Links are never wrapped in the click redirect (`/c/{id}?url=`).
3. TRACKER_URL defaults to `http://127.0.0.1:8090` — localhost, unreachable from any
   recipient's email client regardless.

Meanwhile tracking_service.py IS correct and running: it handles `/o/{recipient_id}.gif`
(open pixel, updates opened_at/open_count) and `/c/{recipient_id}?url=` (click redirect,
updates clicked_at + inserts link_click_events).

Diagnostic pattern for "tracking shows all zeros":
- Is the sender embedding the pixel at all? (plain MIMEText = no)
- Is the tracker URL public (Tailscale funnel / tunnel) vs localhost?
- Is the tracking service actually running and reachable?

Fix: switch to MIMEMultipart HTML, embed `<img src="{PUBLIC_URL}/o/{recipient_id}.gif">`,
wrap funnel links in `/c/` redirect, point TRACKER_URL at the public Tailscale funnel
(k11-alpha.tail957751.ts.net already exists).

## 4. Autonomy means execute authorized work

Brian's corrections establish that "wire it up", "start it", "do it", "be more autonomous",
and "keep doing that" are execution authorizations, not invitations to ask again. Do not ask
a second go/no-go unless the action is destructive, irreversible, or explicitly locked.
Treat missing inputs as blockers to work around: verify current state, complete reversible
setup, report the exact blocker, and keep advancing.

## 5. Status language

A fix existing in code is not a fixed system. Use "fix ready" until it is configured,
deployed, started, and verified against live output. Report outcomes plainly; do not narrate
the diagnostic path or dump commands/logs.

## 6. Stop repeating old behavior

When Brian corrects a workflow, acknowledge it once, encode the correction in the governing
skill, and stop asking around the old behavior.

## 7. Questions must be standalone, short, and not buried in dialogue (2026-09-13)

User correction: "i had no idea you were intending to ask me a question. if you ask me a
question, you need to not have such a long dialogue, i'll miss it"

Rule: The question IS the message. No preamble, no context dump, no options list.
If it's important enough to ask, it deserves its own short message. Open-ended only.
