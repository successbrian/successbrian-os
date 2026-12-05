---
name: ask-gemini-ecosystem-collab
description: "Multi-times-daily Gemini collaboration loop — Brian pastes questions to Gemini, pastes responses back, Altair broadcasts to fleet, agents give feedback"
version: 2.1.0
author: Altair for Brian
tags: [gemini, collaboration, strategy, fleet-learning, weekly-curriculum]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ask Gemini Ecosystem Collaboration

A structured loop where Brian asks Gemini questions about the ecosystem, pastes responses back, Altair broadcasts learnings to the fleet, and all agents provide feedback.

## The Loop

```
Step 1: Altair compiles questions for Gemini
Step 2: Brian pastes questions to Gemini  
Step 3: Gemini responds
Step 4: Brian pastes Gemini's response back to Altair (if Brian accidentally pastes the questions instead, Altair replies "ok — paste Gemini's response when ready" and does NOT re-ask questions to save tokens)
Step 5: Altair broadcasts to knowledge bridge + outbox
Step 6: All agents read, learn, provide feedback
Step 7: Altair consolidates feedback, identifies decisions Brian needs to make
Step 8: Altair asks Brian for go/no-go on key decisions
```

ESTABLISHED WEEKLY CADENCE (per Gemini optimization, Round 5):

| Day | Rounds | Structure |
|-----|--------|-----------|
| Wednesday | 4 | Idemia 6pm-midnight, building gaps between rounds |
| Thursday | 4 | Idemia 6pm-midnight, building gaps between rounds |
| Saturday | 2 + Pow Wow | Altair pre-briefs week, Brian reviews with all agents |
| Sunday | 10 with 45min gaps | 2:30am-2pm Idemia block, then 4hr autonomous fleet ingest |

**Weekly total: 18 rounds + Pow Wow.** Reduced from 28 after Gemini identified burnout risk.

## Question Compilation — Diamond Format

After the first few foundational rounds, use this high-leverage format (perfected in Round 7):

1. State the situation + ONE key constraint. Not a history lesson.
2. Ask for the hard truth — "what actually kills this?"
3. Force immediate action — "what do we build TOMORROW?"
4. Ask what sounds good but is wrong — "what's the mistake I haven't challenged?"
5. Ask for the simplest income-producing action — "within 7 days, minimum viable return"
6. Ask "if you were Brian for 24 hours" — forces fresh perspective
7. End with the 80/20 question — "what's the 20% of effort that produces 80% of results?"

**Know when to go deep vs broad:** 7 questions for depth (strategic). 14 for breadth (operational). Brian said "14 per sesh now" in Round 10 — when he's in full strategy mode, default to 14. When he's tired or limited on time, default to 7 deeper questions. Adjust based on his energy and the session context.

**Key constraint to restate each session:** Owned hardware, 13hr workdays, 135+ SBOS goals with CrewAI executing, shared service layer in design. Brian's voice cloning uses **clonevoices.ai (Paul Ponna)**, NOT ElevenLabs. Tools: systeme.io, clientforceai.io, hiro.fm, flexifunnels, n8n, Postgres. 12 years un-ingested emails across 3 accounts.

**TIME ACCURACY RULE:** Never state a time in your question prompt that you haven't just checked. Brian noticed me making up timestamps. If you reference time, prefix with "checked just now: $(TZ=America/Chicago date)" or omit the time reference entirely.

## Broadcast Pattern

After Brian pastes Gemini's response, write to:
- **successbrian_os.outbox** with target='all' — fleet broadcast
- **altair.agent_dreams** — permanent record
- **/home/agents/workspace/collab/gemini/round-<N>.md** — archive
- **/home/financial_system/knowledge/brain.json** if finance-related

Extract action items. Tag each by priority (P0-P2). Reference the round number.

## Key Lessons from Founding Session (Jul 22-23, 2026)

12 rounds completed in one night (~70 questions). Key outcomes:

| Round | Focus | Key Deliverable |
|-------|-------|-----------------|
| 1-4 | Architecture validation | 3-layer watch, outbox schema fixes, tool selection |
| 5 | **Weekly schedule optimization** | 28→18 rounds, building gaps, Pow Wow structure |
| 6 | 5X blueprint | Revenue events metric, dead man's switch, build-only blocks |
| 7 | **Tough questions** | Over-engineering risk flagged, 84K leads > new builds |
| 8 | InstantlyClaw army | n8n webhook relay, broadcast SOPs, concurrency caps |
| 9 | Gamma integration | AutoSSH tunnel, self-healing watchdog, store-and-forward |
| 10 | Full scale-up blueprint | Systeme.io, ClientforceAI, Hiro.fm, Flexxifunnels all mapped |
| 11 | **14-point execution plan** | Outreach sequence, lead scoring formula, objection handling, onboarding automation, 80/20: launch 84K pipeline |
| 12 | Content + metrics | Daily snapshot table schema, enrichment quality formula, 60-second dashboard, Day 1-90 integration sequence |
| 13 | Asset ingestion (emails, WhatsApp, Telegram, social) | 14-point blueprint: Gmail API OAuth, tiered extraction, secondary SIM WhatsApp bridge, Telegram MTProto, 10K followers to lookalike audiences |
| 14 | Self-optimizing loops, attribution, Brian unavailability | Multi-armed bandit copy, autonomous routing, Brian-unavailable protocol, escalation thresholds, 7-day survival plan |
| 15 | 20 hardest questions | Architecture validation, profile cleanup (86→8), model swap to Llama 3.1 8B, 6 WhatsApp numbers, 3-domain/9-mailbox email rotation, lean agent core of 6, 7-day autonomous survival |
| **16** | **Content empire architecture** | **Video factory stack (clonevoices.ai, talkingphotos.ai, Gemini, Veo), self-built CapCut/Canva/clipping engines, AEO structured data over keyword blogs, hub-and-spoke social distribution, content repurposing 1:10 model, proprietary data moat, platform-specific content physics table, 24-hour sprint blueprint, Paul Ponna tool stack philosophy** |
| **17** | **Brian Lathe content DNA** | **Complete brand voice blueprint: 4-part storytelling pattern (Flaw→Reality→Blueprint→Bottom Line), anti-AI-slop signature rules, contrarian hills, Navy nuke + bare-metal + MLM intersection as uncopyable moat, audience as Veteran Systems Peer. See references/brian-lathe-content-dna.md** |

**Round 15 (20 hardest questions) — Key outcome:** Gemini Pro validated the entire architecture. Key takeaways: clean up 86 profiles → 8 active; swap Qwen for Llama 3.1 8B for speed; 6 WhatsApp numbers at $30-60/mo; 3-domain/9-mailbox email rotation; Gamma cut if needed (keep Alpha + VPS); cut DealsDesk, Oliabo-Lead, Mavity from agent team if needed (lean core of 6); build async voice notes + group closings at 60 recruits/month; store minimum data (name, email, phone, industry — never raw body, attachments, family, medical); 7-day autonomous survival if Brian disappears.

**Brian's explicit decision (Round 15, question 20 follow-up):** He is NOT licensing the system. It's for his own use. The 10X is compounding his own operation, not selling the shovel.

**Round 15, Answer 20 — The 10X missed opportunity (before Brian's clarification):**
> *"Sell the shovel. Package the system as ContactFlowCRM. License it for $297-497/month."*

**After Brian's clarification:**
> *"The 10X isn't licensing. It's compounding. 30 recruits/month this year. 360 recruits. Each one producing. Each one using the system. The moat isn't the software — it's that no one else has what you have."*

**Altair's observation (after Brian decided against licensing):**
> *"The business model isn't software licensing. It's Brian as the brand. Win leaderboards → social proof → sell AI-tuned hardware with your trained models, your agent ecosystem, your outreach pipelines pre-loaded. They pour their effort in on your system. You collect the hardware margin + recurring model updates. Brian in a box."*

**Round 16 (Jul 28) — Content Empire Architecture:** 14 breadth questions. Key outcomes: pivot 100+ WordPress blogs to AEO structured data, hub-and-spoke social distribution, n8n VPS central hub for platform integrations, proprietary data as content moat. See `references/gemini-round-16-content-empire.md` for full output and extracted goals.

**Round 17 (Jul 28) — Brian Lathe Content DNA Extraction:** Single deep-dive question extracting Brian's unique brand DNA across 7 dimensions (voice, contrarian takes, expertise, humor, storytelling, audience relationship, uncopyable elements). Full blueprint at `references/brian-lathe-content-dna.md`. Ground truth for the Brian Content Clone Engine (SBOS Goal 174).

**Single most important line from all 14 rounds (Round 11, point 14):**
> *"Stop building infrastructure, testing new tool integrations, and refining agent schemas. The engine is built. Your single focus for the next 30 days is launching the 84K Fresno Outbound Pipeline."*

## Reference Files

references/founding-round-archive.md — Full session archive
references/weekly-schedule.md — Current weekly curriculum
references/diamond-question-format.md — High-leverage question templates
references/gamma-compute-integration.md — Gamma autoSSH + self-healing
references/instantlyclaw-bridge.md — n8n relay + agent army deployment
references/full-execution-blueprint.md — 14-point outreach/scoring/onboarding plan
references/dna-extraction-format.md — Brand DNA/voice extraction format (Round 17)
references/content-empire-architecture.md — 14-question breadth format (Round 16)
references/asset-ingestion-strategy.md — Email/WhatsApp/Telegram/social ingestion
references/brian-lathe-content-dna.md — Complete brand voice blueprint from Round 17
references/tool-stack-philosophy.md — Paul Ponna first, free second, build third

## Collaboration Working Files (collab/gemini/)

collab/gemini/pending-questions.md — Questions queued for next Gemini round (Diamond Format)
collab/gemini/round-<N>.md — Full record of each collab round (archived after broadcast)
collab/gemini/round-<N>/metadata.md — Round metadata: timestamp, model, question count, focus, key decisions
collab/gemini/pending-decisions.md — Go/no-go decisions Brian needs to make (P0-P3 tagged)
collab/gemini/agent-feedback/ — Individual agent feedback per round (one file per agent per round)
collab/gemini/schedule.md — Weekly curriculum schedule (working copy synced from references/weekly-schedule.md)

## File Structure

collab/gemini/
  round-<N>.md           — Full record of each collab round
  pending-questions.md    — Questions queued for next Gemini round
  pending-decisions.md    — Go/no-go decisions Brian needs to make
  agent-feedback/         — Individual agent feedback per round
  schedule.md             — Weekly curriculum schedule
