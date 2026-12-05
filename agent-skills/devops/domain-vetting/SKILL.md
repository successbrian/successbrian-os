---
name: domain-vetting
description: Conversational domain vetting system — NOT algorithmic scoring. Brian + Altair discuss domain ideas, capture pros/cons/discussion, track research, and make decisions. Tool at domain_vetter.py, data in altair.public.domain_ideas.
version: 1.0.0
tags: [blogging, domain, seo, vetting, conversational]
related_skills: [seo-blog-management, content-funnel]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Domain Vetting — Conversational, Not Algorithmic

Brian explicitly rejected auto-scoring for domain selection: "i'm not so worried about the 'score'. i'm wanting a system that allows us to talk back and forth and holds the data for us properly."

This system is a conversation partner with a database — not an algorithm pretending to be smarter than Brian.

## Triggers

- Brian says "let's vet some domains" or "what domains should I register?"
- Brian throws out a domain idea and wants to talk through it
- Need to review domain candidates for a new blog
- Before registering a domain — capture the reasoning

## The Tool

`/home/successbrian/domain_vetter.py` — CLI tool backed by `altair.public.domain_ideas`.

### Commands

| Command | Purpose |
|---|---|
| `add <domain> <niche> [--keyword X] [--priority high\|medium\|low]` | Drop a new domain idea in the hopper |
| `show <id>` | Full detail — pros, cons, discussion thread, research data |
| `list [--status X] [--priority X] [--niche X]` | See all domains with status icons |
| `pro <id> "reason"` | Add a pro (timestamped) |
| `con <id> "reason"` | Add a con (timestamped) |
| `discuss <id> "note"` | Append to the discussion thread (auto-timestamps) |
| `research <id>` | Interactive — add SEO data (search volume, competition, CPC, availability, pricing) |
| `decide <id> <status>` | Move through pipeline: shortlisted, approved, rejected, acquired, live |
| `next` | Show what needs attention — sorted by priority, then by freshness |

### Status Pipeline

```
new → discussing → researching → shortlisted → approved → acquired → live
                                                   ↘ rejected
```

## Database

`altair.public.domain_ideas` — conversation-first schema:

- Core: `domain_name`, `tld`, `niche`, `primary_keyword`, `priority` (high/medium/low)
- Availability: `available`, `registrar`, `reg_price`, `premium_price`
- Research: `search_volume`, `competition` (low/medium/high — not 1-10), `cpc`
- Discussion: `pros`, `cons`, `discussion` (accumulating threads with timestamps)
- Pipeline: `status`, `verdict_notes`, `discussed_at`, `decided_at`

No algorithmic scoring columns. No weighted composites. Just the conversation, saved.

## Workflow

### How Brian + Altair Use This Together

1. **Brian throws out an idea** → Altair runs `add` to capture it
2. **We discuss** → Altair runs `pro`, `con`, `discuss` as Brian talks
3. **Altair asks questions, pokes holes** — but saves what Brian says, not what Altair thinks
4. **Research phase** → Altair runs `research` when SEO/availability data is available
5. **Decision** → Brian says "approve that one" → Altair runs `decide`
6. **Next** → Altair runs `next` to pull up the next domain for discussion

### Altair's Role in Discussion

- Ask questions that help Brian clarify his thinking
- Point out patterns across domains ("you keep picking .coms under 12 chars")
- Note when a domain overlaps with an existing blog cluster
- Suggest angles Brian might not have considered
- NEVER auto-score or rank — Brian decides what's good

## Pitfalls

- **Do NOT build algorithmic scoring.** Brian explicitly rejected this. The old version had a 4-component weighted scoring engine (SEO 35%, Brand 25%, Monetize 25%, Content 15%) — he said "i'm not so worried about the score." Removed.
- **Do NOT rank domains for Brian.** The `list` command shows priority and status, not computed scores. Let Brian rank them in his head.
- **One site per brand.** If a domain overlaps with an existing blog cluster from `seo-blog-management`, flag it — don't silently create a duplicate.
- **The tool is a notebook, not a judge.** It saves what Brian says. It doesn't tell Brian what to think.

## Cross-References

- **`seo-blog-management`** — for blog TOPIC scoring (100-point matrix). Domain selection is the step BEFORE topic scoring — pick the domain conversationally, THEN score topics algorithmically.
- **`content-funnel`** — consolidation rules (one site per brand). Domain vetting feeds into this.
