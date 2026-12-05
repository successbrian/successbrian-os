---
name: key-player-crm
description: "Use when managing Brian's key-player rolodex."
version: 1.0.0
tags: [relationships, crm, rolodex, graph, key-players, cadence, inner-circle]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Key Player CRM — Brian's Rolodex

The rolodex is Brian's INNER CIRCLE: ~500 people he is ALREADY in connection with and wants
to grow stronger with. It is the OPPOSITE of ContactFlowCRM — never conflate them.

## The distinction (read this first)

- **ContactFlowCRM = OUTBOUND.** Leads, phone/email outreach, the daily grind of ACQUISITION.
- **Key Player CRM = INNER CIRCLE.** People already connected; the work is DEEPENING, working
  CLOSER, and a RECIPROCAL inside-scoop exchange ("sharing the latest findings" both ways).

When Brian discovers something new (Colibri, OpenClaw, a hardware insight), the rolodex answers
"who in my inner circle should get this scoop?" — NOT "who do I cold-call?". The touches table is
an EXCHANGE log (shared-insight / received-insight / collaborating), not a call log.

## It is a GRAPH, not a tree

People connect to MANY things in parallel. A real example (Joel Therien): he → Got Backup (owns,
CEO) + email marketing (involved_in) + web hosting (involved_in) + Zoom training (involved_in) +
social media (active_on) + his wife (spouse) + dozens of other people. A tree forces one parent;
a graph lets edges assemble the network. "Who else is connected to Joel through email marketing?"
is a graph walk, not a stored field — the moment another person gets an edge to "email marketing",
the graph reveals they're connected to Joel without it ever being written down.

## The watchlist pattern

The rolodex sits IN FRONT of the oceans (AnythingLLM = millions, second_brain, people_unified.
people.people). Incoming content (news / email / search / intel dumps) is checked against
`key_player_identifiers` FIRST; a match → surface to Brian with that player's full file + log to
their touch trail; no match → sink into the ocean. Watchlist first, haystack second.

## Cadence — stay abreast every 2 weeks minimum

`cadence_days = 14` floor for every player. ~500 players ÷ 14 days ≈ 36 checked/day, rotating, so
nobody goes >2 weeks without a look. Tiered: A (deep, daily/weekly) / B (warm, weekly/monthly) /
C (long tail, biweekly sweep for "not touched in 60/90 days"). A "check" = signal matches (email/
news/intel) cheap first, then a fresh search on name/company/domain; surface anything new, else
just update `last_checked_date` so nothing silently goes stale.

## Schema (altair DB — alongside second_brain)

```sql
CREATE TABLE key_players (
    id SERIAL PRIMARY KEY, name TEXT NOT NULL, company TEXT, role TEXT,
    tier TEXT NOT NULL DEFAULT 'C',          -- A / B / C
    why_they_matter TEXT,                    -- the needle they move
    relationship_state TEXT, relationship_goal TEXT, the_angle TEXT,
    location TEXT, contact_info TEXT,
    last_touch_date DATE, next_touch_date DATE,
    last_checked_date DATE, cadence_days INT NOT NULL DEFAULT 14,
    status TEXT NOT NULL DEFAULT 'active',   -- active / dormant / closed
    notes TEXT, created_at TIMESTAMPTZ DEFAULT now(), updated_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE key_player_touches (           -- EXCHANGE log, not a call log
    id SERIAL PRIMARY KEY, player_id INT REFERENCES key_players(id) ON DELETE CASCADE,
    touch_date DATE DEFAULT now(), touch_type TEXT,   -- shared-insight / received-insight / collaborating / planted-seed / meeting / email
    summary TEXT, next_step TEXT, created_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE key_player_identifiers (       -- the matcher
    id SERIAL PRIMARY KEY, player_id INT REFERENCES key_players(id) ON DELETE CASCADE,
    id_type TEXT NOT NULL,                  -- name / alias / company / domain / email / handle / url
    id_value TEXT NOT NULL                  -- normalized lowercased
);
CREATE TABLE kpg_nodes (                    -- the people graph
    id SERIAL PRIMARY KEY, node_type TEXT NOT NULL,  -- person / org / domain / topic / project
    name TEXT NOT NULL, player_id INT REFERENCES key_players(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE kpg_edges (
    id SERIAL PRIMARY KEY, source_id INT REFERENCES kpg_nodes(id) ON DELETE CASCADE,
    target_id INT REFERENCES kpg_nodes(id) ON DELETE CASCADE,
    edge_type TEXT NOT NULL,                -- owns / works_at / involved_in / active_on / spouse / knows / connected_through
    label TEXT, created_at TIMESTAMPTZ DEFAULT now()
);
```

## Workflow — capture FAST, enrich in BACKGROUND

Brian narrates intel piece by piece (a name, a spouse's origin, a social habit). Do NOT write +
run a DB/script per snippet inline — that is the "too slow" failure mode he calls out. Front-end:
append to a fast note + reply 1-2 lines. Background: batch the schema writes, graph edges,
identifier extraction, and watchlist wiring via delegate_task / terminal background at a natural
checkpoint. This applies to ANY data-narration session, not just the rolodex.

## Pitfalls

- Do not drift back to treating this as a lead list. It is inner circle + reciprocal scoop.
- Do not guess names / handles / emails — ask. A wrong identifier poisons the matcher.
- A key player's spouse is usually a key player too — capture as her own node + a spouse edge.
- The graph, not a flat table, is what makes "who else knows Joel" answerable — keep adding edges
  (through what / via what) as you learn them.
- Location + origins are the "deep relationship" detail that distinguishes the rolodex from a
  CRM — capture them, don't dismiss them as trivia.
