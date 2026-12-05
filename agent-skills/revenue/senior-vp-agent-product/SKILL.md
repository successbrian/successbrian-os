---
name: senior-vp-agent-product
description: Use when Brian works on the Senior VP Agent product.
version: 1.0.0
tags: [product, architecture, altair, lyra, worker-builder, qlora, github, clickstaff]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Senior VP Agent Product (Altair + SuccessBrian-OS/Lyra)

Brian's flagship product direction = Initiative 31 "ClickStaff AI — Multi-Agent Chief of Staff
Platform". Load this whenever Brian talks about building/promoting "the Senior VP Agent",
"Altair-Sr-VP-Agent", Lyra, or the self-improving OS — so you don't re-derive the design from
his terse fragments (it took a full session to assemble this picture).

## The thesis (one paragraph)

Ship a **worker-builder, not a workforce**. The product is a senior-VP agent you chat with
(Altair) backed by a headless operator (Lyra) that is never chatted with — so Lyra ships lean
(no chat/connection/gateway code). Lyra autonomously builds a fleet of specialized workers
tuned to the user's specific ecosystem, continuously fine-tunes them, actively optimizes token
usage, and (with Altair) trains its own QLoRA models. The differentiator vs every other
multi-agent framework: they ship FIXED agents the user configures; this ships an agent that
grows and sharpens the user's own team. Short pitch: "an agent that builds and sharpens your
own agent team."

## Architecture (two-tier)

- **Altair** = conversational front-end. Ships ALL chat/connection/gateway/TTS skills; the only
  agent the user chats with. Captures intent, delegates, reports fast.
- **Lyra** = headless OS operator (not chatted with). Owns the heavy lifting: running
  SuccessBrian-OS, vibe coding, research, MSV scraping, ensuring initiatives actually run and
  are effective. Autonomously: builds the worker fleet, tunes workers, optimizes token usage,
  trains QLoRA models. It is NOT told to build — it does it on its own and keeps improving them.
- **Shared context is SCOPED**, not total: system health, system architecture, system
  improvement. Altair ↔ Lyra communicate 24/7 on exactly those (Goal 1801).
- **Named model fleet** (PUBLIC, spans all three products): Chuck (2B lead tagger), Penny (7B
  extraction workhorse), Morpheus (14B deep analysis), Shakespeare (content), Prometheus
  32K/128K, Vision/Code/Embeddings/Speech. Each QLoRA-tuned for one narrow job —
  "decompose, don't brute-force." A 2B can be impressive at ITS narrow job but has a hard
  ceiling for general reasoning (see model-fleet-locked).
- **Brian's SUCCESS STRATEGY (Sep 16) = named models + QLoRA training + local/process
  efficiency, all PUBLIC.** The whole ecosystem (Altair-SrVP, SBOS/Lyra, CMS) must KNOW these
  named models and use them consistently WITHOUT conflation (drop stale tier names
  q8/g12/d32/d70; no drifting model→job assignments). Fleet state as of Sep 16: local Ollama =
  Chuck (MiniCPM5-2B) + Penny (qwen2.5:7b) ONLY — Router (qwen2.5:1.5b) folded into Chuck,
  qwen3:8b removed (dead weight). Penny re-baseline to a newer 7-8B is PARKED, not decided.

## The three public products

1. **Altair / Senior VP Agent** → repo `successbrian/altair-senior-vp-agent` (public Hermes fork)
2. **SuccessBrian-OS + Lyra** → repo `successbrian/successbrian-os` (public; worker_builder.py
   is the runnable pattern, ARCHITECTURE.md the story)
3. **SuccessBrian-CMS** → named in strategy but NO public repo yet (flag when building)

Private forever: `successbrian/altair-brain` (SOUL, skills, scripts, alpha). Share the recipe,
never the restaurant (see open-source-visibility).

## The honest risk (say this when Brian asks "is it serious?")

The entire claim rests on "the agents train/tune their own models and it actually gets
better" — the most over-promised sentence in AI. QLoRA is real and the pipeline exists, but
"autonomous self-training that provably improves" is the unproven hard part. The single move
that turns it from idea into product: ONE public demo — train a small model (e.g. Chuck on
lead-tagging) and show a measurable metric move (accuracy up, or token spend down). Keep the
self-training claim scoped honest or it reads as hype.

## Target market & go-to-market (Sep 16, 2026)

NOT enterprise — Brian can't serve it (no SLA/compliance/sales org) and doesn't want to.
The buyer: **entrepreneurs like Brian + SMBs up to a ceiling**, open to AI, social media
marketing, blogging, and local AI. Cost-sensitive, AI-curious, run their own marketing.

**Beachhead = bloggers getting into agentic AI.** They have the #1 pain (consistent content),
are technical enough to self-host open-source but aren't enterprise buyers, AND they're the
megaphone: adopt the CMS → write "how I set up SuccessBrian-CMS" → audience sees → more
adoption → footer credit rides along. Adoption and distribution are the SAME motion (the
WordPress play). This one audience makes all three products coherent: CMS = their tool,
Altair = the agent that runs it while they sleep, SBOS/Lyra = the cheap-local engine.

**Positioning rule:** lead with OUTCOME ("your content, social, and outreach on autopilot, on
AI you own"), not the tech. The named-models/QLoRA/worker-builder story is the MAGNET for the
technically-curious + Brian's JV/AI-YouTuber peers; the outcome is what CLOSES the SMB. #1
objection = setup friction ("run this on a server" is where they bounce) → ship near-zero-install
or a hosted/managed tier; local is the differentiator, not their burden.

**Content engine scope (ship as a public feature):** handles ALL blogging for a user — Medium,
Substack, and niche blogs via successbrian-cms (multi-tenant, site_id). CADENCE IS UNRESOLVED —
do NOT assert a number as settled. Prior docs conflict: content-monolith maps a 6-domain
DAY-ROTATED schedule (1 Medium teaser/day Mon–Sat, Substack long-form the day BEFORE, Sunday
rest = 6 Medium + 6 Substack/week, 1:1), while content-funnel lists "output target 28
pieces/week (14 Substack + 14 Medium)". Brian said "6 Medium/week, Substack MORE frequent" this
session, matching neither exactly — flag as an open decision. Baking the blogging flow into the
product is RECIPE, not alpha — ship the content-generation machine (agent turns build-log into
posts), never the data/techniques/numbers.

**Token usage is a PUBLIC metric, not a secret.** "Know exactly what your AI consumes" is a
selling point. Lyra actively optimizing token usage = a crisp, measurable self-improvement win
(track per-process tokens in/out + cost; shrink it over time). See model-fleet and tasks
15264/15265.

## Monetization & contact model (Sep 16, later)

- **Business model: $495/mo coaching.** Open-source build is top-of-funnel + proof; the actual
  business is high-ticket coaching. Loud adopters → coaching clients. Coaching is time-for-money
  (caps at N clients), not SaaS-scale. Dogfood loop: run the coaching ON the product itself.
  Needs a clear bridge (tool gets them 80%, coaching fills "apply it to MY business") + a crisp
  offer definition.
- **Contact model = identity + stream-membership (NOT siloed lead tables).** Person (canonical
  identity, dedup name+city+state) → Streams (user-defined: Oliabo, coaching clients, vendors,
  JV partners) → Membership (person's state per stream). "Many lead types" = one person, many
  memberships. Generalizes people_unified + oliabo_leads; ContactFlowCRM becomes ONE stream.
  Mechanism ships, data stays private.
- **Domain-focus feature:** per-domain focus weight; primary = highest weight; engine allocates
  slots/CTAs/repurposing proportionally; user re-ranks to shift focus (Brian's Oliabo→Zilara
  shift). Universal SMB need ("what am I pushing hardest now?") — strongest "people like me" PMF.
- **Coaching-program layer:** ship as template on top of core primitives (content + email drip +
  scheduling + client-roster-as-a-domain), NOT a separate CRM/billing system. Ship core content
  engine first, then this as the flagship dogfood use-case.
- **Health domain (correction):** Zilara/trafficstreemz PRIMARY now (was Oliabo); includes
  Neumi, Le-Vel, lifewise.biz + future health affiliate programs. content-monolith's
  "Neumi/Le-Vel NOT active" is STALE.

- **Monetization is a 3-tier ladder, not coaching alone.** (1) Open-source = authority + reach +
  proof. (2) $495/mo coaching = recurring, done-WITH-you. (3) Custom builds = done-FOR-you,
  high-ticket (5–20× a coaching month). Each custom build must route its GENERALIZABLE learnings
  back into the open-source core (productize-the-consulting loop) — client data stays private,
  improvements become the public roadmap. Custom builds are the most time-for-money work: price
  high or scope tight.

## Full product scope ("all in one place" IS the moat)

successbrian-os manages, in ONE self-hosted agent-driven system: social media strategy, blogging
strategy, SEO strategy, email marketing strategy, video content strategy (multi-platform), daily
research, daily content generation, and intel discovery. Pitch: "your entire marketing + content
+ intel operation, run by agents on hardware you own." The moat is NOT any single feature (each
has a dedicated tool: Buffer/Jasper/Semrush/Mailchimp) — it's the INTEGRATED LOOP: intel →
research → content gen → SEO → email → social → video, each feeding the next, eight tools
collapsed into one machine sharing the named-model brain. Scope is ambitious but defensible
because every module is thin (shared primitives: named models, Person/Stream/Membership,
domain-focus, content engine).

## CRM-lite architecture (system of ENGAGEMENT, never system of RECORD)

- SBOS owns natively (CRM lite): Person/Stream/Membership + the minimal contact surfaces —
  canonical contact, tags, stage/status per relationship, notes, tasks/follow-ups w/ due dates,
  activity timeline. Nothing more.
- Delegate to full tools (they stay system of record): full CRM (ContactFlowCRM/HubSpot/Pipedrive)
  for deals/lead-scoring/sequences; Stripe for billing (read payment state via webhook, never
  store cards); Calendly/Google Calendar for scheduling; SES for email delivery.
- Integration = webhook-first + per-connector field-mapping config (YAML/JSON), explicit sync
  direction (inbound for CRMs, bidirectional for utilities). New tool = new config file, zero
  code. No hardcoded connectors.
- Coaching client = Person with Membership in a "coaching" Stream — no separate entity. Session
  dates mirror from Calendly; deliverables/check-ins = Membership tasks; billing = Stripe
  webhooks flipping Membership active/payment-pending (auto-creates a follow-up).
- Full detail: `references/crm-lite-architecture-2026-09.md`.

## SBOS home (don't duplicate — check first)

- Initiative 31 = ClickStaff AI — Multi-Agent Chief of Staff Platform.
- Goals: 1796 competitive landscape, 1797 positioning, 1798 GTM/sellability,
  1801 Altair↔Lyra deep integration, 1808 two-tier product architecture.
- Token telemetry + Lyra token-optimization = tasks 15264/15265 under 1808.

## References

- `references/competitive-landscape-2026.md` — the background-agents / agent-inbox / async-tools
  landscape and why the wedge is currently unowned.
- `references/model-fleet-and-chuck-capability-2026-09.md` — fleet canon (no-conflation), Chuck
  capability map, load-share estimate, candidate narrow jobs, efficiency math.
- `references/crm-lite-architecture-2026-09.md` — CRM-lite design: system-of-engagement vs
  system-of-record, webhook + field-mapping integration, coaching-as-a-Stream.
- `references/public-ship-content-features-2026-09.md` — 15 generalizable content/marketing
  features to ship + the 11 private items to keep out.
