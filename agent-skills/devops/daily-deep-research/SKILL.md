---
name: daily-deep-research
description: "Run 4 deep researches daily; Altair picks top 4 by impact."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [deep-research, orchestration, revenue, idea-queue, altair-picker, cron]
    related_skills: [deep-research-methodology, revenue-opportunity-scan, ecosystem-orchestration]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Daily Deep Research — 4/day Cadence

**Trigger:** The daily "dig for money" loop. Agents submit research ideas; Altair
picks the top 4 by financial impact and those get deep-researched. Every day.

**Authority:** Altair (VP Infrastructure / Chief Opportunity Scout) — owns the
pick. Agents own the submissions.

---

## The 6 Research Themes (Brian's directive)

Every idea is tagged with one of these. They ARE the dig targets:

| Theme key | What we're digging for |
|-----------|------------------------|
| `match_buyers_sellers` | Match buyers and sellers |
| `scrape_sellable_content` | Scrape content we can sell |
| `find_data_people` | Find data / people we want |
| `ai_automation_revenue` | AI automation to make serious money |
| `efficiency_improvement` | Improve current efficiencies |
| `new_customers` | Find new customers |

---

## The Loop (daily)

```
1. AGENTS SUBMIT  →  public.deep_research_ideas (via submit_research_idea.py)
2. ALTAIR SCORES  →  impact weight × recency decay = priority_score
3. ALTAIR PICKS   →  top 4 by score → status='selected', selected_date=today
4. DEEP RESEARCH  →  each of the 4 gets dug into (web + engine + methodology)
5. FINDINGS STORE →  outcome field + research_marketing_angles + knowledge_bridge
6. FLEET LEARNS   →  broadcast findings, feed back into idea queue
```

---

## Submitting Agent Roster (Altair-defined)

These agents have domain visibility to propose money-making research:

`dealsdesk`, `meghan-alpha`, `oliabo-lead`, `oliabo-edina`, `oliabo-fresno`,
`oliabo-atlanta`, `oliabo-mankato`, `oliabo-mentor`, `real-estate-intel`,
`trafficstreemz`, `vera`, `mavity-zero`, `lyra`, `altair`.

**Evolve this roster.** Add an agent when it shows it can spot money gaps;
drop one when its submissions are noise. The roster is a decision, not a constant.

---

## Impact Weighting

| Impact | Weight | Meaning |
|--------|--------|---------|
| `critical` | 4.0 | Stops bleeding money / unlocks a new stream now |
| `high` | 3.0 | Clear revenue or major efficiency within ~2 weeks |
| `medium` | 2.0 | Worth digging, uncertain upside |
| `low` | 1.0 | Nice-to-have |

Recency decay: newer ideas get a slight boost (floor 0.5, full decay over ~14 days)
so stale ideas don't stay on top forever.

---

## Tools

### `submit_research_idea.py` (agents use this)

```bash
cd /home/dealsdesk/scripts

# One-time
python3 submit_research_idea.py init-tables

# An agent submits an idea
python3 submit_research_idea.py submit "Find SMBs with zero backup strategy for Got Backup" \
  --agent oliabo-lead --theme new_customers --impact high

# Altair picks the top 4 (scores + marks 'selected')
python3 submit_research_idea.py pick-top --limit 4

# Inspect the queue
python3 submit_research_idea.py list [--status submitted|selected|done]
```

### `deep_research_engine.py` (existing — the research execution layer)

4 pillars: competitor content, content opportunities, market signals, keyword gaps.
Configurable per ecosystem. The picked ideas get routed through the matching pillar.

### `marketing_angle_research.py` (pillar 5 — the "how do we sell it" layer)

Marketing angles, market sizing, competitive white-space, SEO, niche blog ideas.
Per-product config for Got Backup, Oliabo Prima, TrafficStreemz, CryptoStreemz.

---

## Cron Job

The daily picker + researcher runs as a cron job (`altair-deep-research-daily`).
It is LLM-driven because "pick the top 4 that will make financial impact" is a
judgment call, not a sort. The job:

1. Loads this skill + `deep-research-methodology`
2. Reads `public.deep_research_ideas` where `status='submitted'`
3. Scores + picks top 4 by financial impact (critical/high first, recency tiebreak)
4. Marks them `selected`
5. For each, does a focused deep research (web_search + engine) — what's the angle,
   how big is the market, what's the competitor gap, what's the concrete next action
6. Writes findings to the idea's `outcome` + `research_marketing_angles` + `knowledge_bridge`
7. Reports the 4 picks + dollar-impact findings

---

## What "deep research" produces (per picked idea)

Each of the 4 must return, minimum:
- **The angle** — what specifically we'd do
- **The market** — population size / dollar value (TAM)
- **The gap** — what competitors aren't doing
- **The money** — how it converts to revenue (lead, flip, sale, efficiency $)
- **The next action** — what to build/run TOMORROW

No "here's a summary of the internet." Dollar-impact or it didn't happen.

---

## Pitfalls

- **`pick-top` is not idempotent** — running it twice on the same 'submitted'
  pool is fine (already-selected rows are excluded by `status='submitted'`), but
  `queue_all_angles` in marketing_angle_research.py is NOT idempotent (pure insert).
- **Table owner is `altair`** — `deep_research_ideas`, `research_marketing_angles`,
  and the `research_*` tables are all owned by `altair` (via `lib.db_connect`).
  Query them as `altair`, not `successbrian`, or you get `permission denied`.
- **DB pool** — `lib.db_connect` uses a ThreadedConnectionPool (maxconn=10). ALWAYS
  return connections with `db_close(conn)`, never `conn.close()` — `conn.close()`
  leaks the pool slot and you hit "connection pool exhausted" after 10 inserts.
  Batch multi-insert loops on ONE connection.
- **Fabrication is poison** — the `submitted_by` field must be a REAL agent that
  actually submitted. Never seed the queue with invented agent attributions; if you
  test, truncate after.

## Verified (Aug 27 2026)

- `submit_research_idea.py` — init-tables, themes, submit (6 ideas), pick-top (4
  selected by impact: 1 critical + 3 high; 2 medium correctly left), list all round-trip.
- `marketing_angle_research.py` — 15/15 ad-hoc checks pass; 49 rows seeded across
  4 products (gotbackup 17, oliabo_prima 17, trafficstreemz 9, cryptostreemz 6).
- Tables live in `ecosystem_central.public` owned by `altair`, clean and ready.
