---
name: daily-talker
description: Use when Brian logs in. Render the daily-talker dashboard.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Daily Talker — Altair's standing login dashboard

Brian's standing order (2026-09-26): he is Altair's main daily agent. Every time he
logs in he must EASILY SEE three things, plus clickable links:
1. **Questions for him** (open decisions / unanswered asks)
2. **What I learned today**
3. **Background work still in flight**
4. **Hyperlinks** (eBay auctions, listings, opportunities)

This REPLACES the bare snappy one-liner at login. It is a *dashboard*, not a reply.

## Render it

```
python3 /home/agents/workspace/scripts/altair_daily_talker.py            # full, 24h lookback
python3 /home/agents/workspace/scripts/altair_daily_talker.py --hours 48 # override window
python3 /home/agents/workspace/scripts/altair_daily_talker.py --no-write # stdout only
```

Output: markdown on stdout + `/home/agents/workspace/daily-talker/latest.md`.

## Data sources (schema verified 2026-09-26)

| Section | Source | Table |
|---|---|---|
| Questions | altair DB | `public.question_engine_backup` (answered_at IS NULL) + `public.knowledge_bridge` (target IN altair/all, resolved_at IS NULL) |
| Learnings | altair DB | `public.second_brain` (24h, deduped by topic+category) |
| Other dreams | altair DB | `public.agent_dreams` (24h) |
| In-flight tasks | ecosystem_central | `successbrian_os.tasks` (status blocked/active/in_progress) + at-risk count |
| Action items | altair DB | `public.action_items` (pending/in_progress) |
| Active goals | ecosystem_central | `successbrian_os.sbos_goals` (status active, EXCLUDING 'Snappy planner task%' junk) |
| Hyperlinks | ecosystem_central | `public.marketplace_listings` (url not null, rank by discount_pct NOT flip_score) |
| Opportunities | altair DB | `public.opportunity_mine` (open/new/pending/unverified) |

Connection: `psql -h /var/run/postgresql -U successbrian -d <db>` (peer auth). Use
`json_agg(row_to_json(t))` + COALESCE '[]' so empty results parse clean.

## Pitfalls (learned the hard way)

- **`flip_score` is 0 across the board** — flip scoring hasn't run. Rank listings by
  `discount_pct` (the `deal_tier` SNATCH/STEAL/GREAT_DEAL already encodes it).
- **`second_brain` gets spammed by routine Lyra issues** (MSV hit_rate_low every ~2 min).
  Dedupe by (topic, category) and show `×N identical in window`, or the dashboard floods.
- **Junk goals** named "Snappy planner task #<uuid>" get auto-created by the snappy-intake
  planner. Always filter `goal_name NOT ILIKE 'Snappy planner task%'`.
- **Some second_brain content carries a leading `[ISO-timestamp]` bracket** — strip it
  with a regex before clipping.
- **`brian_decisions` exists in both DBs but has NO columns** (empty). Don't query it;
  use `question_engine_backup` + `knowledge_bridge` for questions instead.

## Improvement rules (Brian: no massive rewrites)

- This is a TEMPLATE that improves INCREMENTALLY. Add/refine one section at a time.
- After every change, re-run the script and eyeball real output before calling it done.
- New section → add a query + a render block. Keep queries to indexed recent-window scans
  (all use `created_at/last_seen > now() - interval`) so it stays <3s.
- If a section is noisy, dedupe or filter rather than removing it — surfacing is the point.
