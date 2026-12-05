---
name: oliabo-campaign
description: Oliabo Lead VP campaign management - geographic name discovery, shared enrichment, retail customer MRR via Affiliate commissions (25% L1), and influencer recruitment via MLM/affiliate hybrid comp plan.
tags: [oliabo, network-marketing, geographic-hopping, enrichment, shared-fabric, influencer-marketing]
related_skills: [dealsdesk-ecosystem, agent-provisioning, scraper-infrastructure]
version: 2.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Oliabo Campaign - Affiliate MRR & Influencer Recruitment

## Executive Summary

Oliabo Lead has VP status and full charge of the Oliabo campaign. The campaign has two acquisition engines:

1. **Retail customer acquisition** — geographic name discovery, enrichment, and direct outreach to build recurring customer orders (25% commission on every order forever)
2. **Influencer/affiliate recruitment** — recruiting creators who promote Oliabo to their audiences via the unique MLM/affiliate hybrid comp plan

**The goal is compounding MRR, not downline building.** 30 new retail customers per month, every month. See `references/retail-customer-acquisition-strategy.md` for the full acquisition playbook.

**Critical positioning:** Brian is an independent Oliabo Affiliate, not a corporate marketing department. He recruits influencers because the comp plan is genuinely good for them — 25% on first order + 25% on every reorder, forever. The MLM/affiliate hybrid is the VALUE PROPOSITION, not something to hide or downplay.

### Influencer Campaign Philosophy
- **Lead with the comp plan.** 25% flat on all orders forever beats standard 15-30%/10% recurring.
- **Do not hide the MLM structure.** The unilevel is what makes the recurring commission sustainable — it's not a bug, it's the mechanism.
- **Brian recruits personally.** Some targets are personal relationships (Neil Johnson = Minnesota friend/connection). Others are business partnerships (Al Bladez).
- **No angle control.** Brian provides product access + affiliate opportunity. The influencer decides how to talk about it. No content briefs, no messaging requirements.

## Campaign Structure

### Oliabo Lead (VP)
- **Role:** Full charge of Oliabo campaign
- **Responsibilities:** Enrichment, scouting, discovery, retail customer acquisition
- **Income model:** Free Affiliate, Rank REP, 25% commission on direct retail customer orders (first + all reorders)
- **Income goals:** $2K/mo then $5K/mo then $10K/mo then $100K/mo
- **$100K/mo trigger:** Determine ongoing maintenance mode
- **Manages:** All discovery and enrichment for the campaign
- **Reports to:** Brian (via A2A bridge)

### Critical Model Distinction
- **Retail customers** = 25% commission on every order forever
- **Brand Reps** = 5% commission on their reorders (drastically lower)
- The funnel message is "buy this product" not "join my team"
- Do NOT recruit reps as a strategy — recruit customers

### Altair (Infrastructure)
- **Role:** Manages the shared enrichment architecture
- **Responsibilities:** /home/people_enricher/ infrastructure, systemd services, health API, watchdog, monitoring
- **Does NOT manage:** Campaign strategy, target areas, hopping decisions
- **Does NOT override:** Brian's influencer decisions. Gemini's brand-safety recommendations are research input only. Brian's calls override.

### Got Backup Campaign
- **Status:** On hold until ecosystem is ready
- **Trigger:** Ecosystem stability confirmed (all services running, enrichment producing results, monitoring accurate)

## Geographic Hopping System

### How It Works
1. **Scout a metro area** - Deploy scouts to a target metro (e.g., Dallas-Fort Worth, 150-mile radius)
2. **Discover names** - Scouts find names from chamber of commerce, obituaries, public records, business directories, news, social media
3. **Measure coverage** - Track discovered names vs. estimated metro population
4. **Hop at 45-65%** - When coverage reaches 45-65%, move to the next prime target area
5. **Enrich automatically** - Discovered names flow into /home/people_enricher/ for enrichment
6. **Repeat** - Continuous hopping, never staying in one area too long

### Current Target
- **Metro:** Dallas & Fort Worth, TX
- **Radius:** 150 miles
- **Coverage target:** 45-65%
- **Status:** Active scouting

### Prime Target Selection Criteria
1. Population size
2. Business density
3. Data availability (chamber, obituaries, public records)
4. Geographic diversity (hop around the country)

## Shared Enrichment Architecture

### /home/people_enricher/ Structure
```
config/           - enrichment_targets.yaml, scraper_config.yaml
scrapers/         - msv/, holehe/, maigret/, vera/, searxng/, chamber/
workers/          - base_worker.py, msv_worker.py, enrichment_worker.py, scout_worker.py
services/         - health_api.py (port 8082)
monitoring/       - watchdog.py
scripts/          - deploy.sh, status.sh, migrate.sh
systemd/          - msv-worker@.service, enrichment-worker.service, scout-worker.service, watchdog.service, health-api.service
```

### Active Services (8 running)
| Service | Port | Purpose |
|---------|------|---------|
| msv-worker@1-4 | - | MSV scraper workers |
| enrichment-worker | - | Holehe/maigret/vera orchestrator |
| scout-worker | - | People discovery worker |
| watchdog | - | Auto-restart dead workers, Telegram alerts |
| health-api | 8082 | /health, /metrics endpoints |

### Discovery to Enrichment Flow
1. Scouts discover names - insert into shared queue
2. /home/people_enricher/ workers pick up names from queue
3. Enrichment: MSV lookups, holehe email checks, maigret social profiles, vera email enrichment, searxng deep research
4. Enriched results tagged with pipeline and geo metadata
5. Business pipelines (Oliabo, Got Backup, Neumi) consume via API

## Income Goal Ramp

| Phase | Monthly Income | Status |
|-------|---------------|--------|
| Phase 1 | $2,000/mo | Active - DFW scouting |
| Phase 2 | $5,000/mo | Pending - after Phase 1 |
| Phase 3 | $10,000/mo | Pending - after Phase 2 |
| Phase 4 | $100,000/mo | Pending - after Phase 3 |
| Maintenance | $100K+ ongoing | Trigger: reach $100K/mo |

**Model basis:** 25% commission on retail customer orders via free Affiliate enrollment. See `references/premiopay-compensation-plan.md` for full comp details.

## Influencer Acquisition Channel

### Why Oliabo Is Influencer-Friendly
- 25% lifetime commission = industry-standard affiliate economics
- "Lifetime commissions" = hardcoded referral = recurring revenue for the influencer
- No MLM baggage in pitch = "recommending a product," not "building a team"
- 4 products = 4 content angles (EVOO recipes, Flex pain relief, bundle lifestyle, gift guides)
- 14 countries = US + global reach
- Free enrollment, $0 cost = zero risk for influencers to test

### Influencer Tiers

| Tier | Follower Range | Examples | Approach |
|------|---------------|----------|----------|
| **Tier 1: Micro** | 1K-100K | Food creators, wellness coaches, Mediterranean diet accounts | Free product + affiliate link. High engagement, accessible. |
| **Tier 2: Nano** | 100-10K | Pickleball players, CrossFit boxes, arthritis communities, "healthy aging" accounts | Free product + personal message. Hyper-engaged, often just need samples. |
| **Tier 3: Practitioner-Influencers** | 10K-500K+ | Chiros, PTs, FM docs with social presence | Clinician sample pack + 25% patient discount offer. Highest leverage per relationship. |

### Confirmed High-Priority Target: Al Bladez

| Attribute | Value |
|-----------|-------|
| Platform | YouTube (1.38M subs), Instagram, TikTok, secondary YT channel |
| Handle | @therealalbladez (primary YT), @albladez (IG/TikTok), @lifewithalbladez (secondary YT) |
| Content | "Oddly satisfying" overgrown lawn makeovers, free service, philanthropic tone |
| Posting freq | Every 1-2 weeks, high-production |
| Views per video | 190K–600K |
| Audience | DIY homeowners, landscapers, working-class viewers |
| Affiliate history | YES — custom promo codes (albladez10), outdoor brands (Ballard Inc., Kujo Yardwear) |

**Health intelligence (Aug 31, 2026):** Al disclosed stomach/gut issues, stress, anxiety, and fatigue in a May 27, 2026 video titled "I Can't ignore this anymore..." He called it a "breaking point" and is seeing doctors to get answers. His wife Shiloh cooks family meals on his vlog channel (Life With Al Bladez). If Oliabo genuinely helps his gut health, he may become a lifelong authentic advocate — not just a paid promoter.

**Product fit:**
- **Prima/EVOO = HERO** — gut inflammation, stomach lining support, natural cooking ingredient his wife already uses
- **Flex = SUPPORT** — post-mowing physical recovery, joint relief
- **Approach:** Relationship-first, not transactional. No flat fee needed initially.

**Contact:** Gmlawncare2020@gmail.com (listed in video descriptions for brand deals)
**Secondary:** Instagram DM @albladez if no email response
**Backup entry point:** Shiloh's channel (Life With Al Bladez) if Al's inbox is slow

### Al Bladez Outreach Protocol

**Pitch sequence:**
1. Ship Creator Recovery Kit (Prima + Flex + handwritten note)
2. Send outreach email referencing July 14 video (\"Code Enforcement PULLED UP on me While I Was Mowing\") + health journey, leading with gut health, zero pressure
3. Wait 2-3 weeks for him to test on himself
4. If positive response → discuss affiliate partnership (no flat fee initially)
5. If he wants to create content → Content Integration Agreement + custom promo code

**Handwritten note tone:** Sensitive, genuine, zero-expectation. See `references/influencer-research-log.md` for exact note template.

**FTC compliance:** Verbal + written disclosure required. Conversational language preferred over "#ad" for conversion. NEVER mention unilevel/team building in creator content.

### Neil Johnson (Lumberjack Logic) — ACTIVE TARGET ⚠️

| Attribute | Value |
|-----------|-------|
| Platform | YouTube + Podcast |
| Subscribers | 245K |
| Location | Minnesota |
| Content | Highly sensationalized political commentary |
| Affiliate history | MyPillow (promo code "Lumberjack"), Midas Gold Group, Meat! processing equipment |
| Platforms | Also active on Truth Social, Gab, Rumble |
| Campaign status | ACTIVE — Brian's personal connection, separate from Al Bladez campaign |

**Note:** Neil is an active target per Brian's explicit override. He and Brian share personal values, friends, and cultural positioning. Their audiences sync. Brian is an independent Affiliate offering product access + commission — not a corporate marketing department representing Oliabo brand alignment.

### Neil Johnson Campaign Principles (Brian's Instructions)

1. **Brian does NOT control Neil's angles.** If Neil grabs Oliabo, Brian will NOT push him on what angles to use. Neil knows his audience. Brian's role is to provide product access and affiliate opportunity, not content direction.
2. **It's not Brian's brand to dictate.** Neil is an independent creator. The relationship is product access + commission, not brand alignment or messaging control.
3. **The outreach must reflect this.** No "here's how you should talk about it" language. No content briefs. No angle requirements. Just: "Try it, if it works, here's how you earn from it."

### FTC Compliance for Influencer Content
- Required disclosure: `#ad`, `#sponsored`, or "I earn a commission if you use my link"
- Standard affiliate disclosure applies as long as creator promotes physical product to retail buyers
- **Critical:** If creator mentions MLM structure or attempts to recruit builders, strict FTC earnings claim guidelines trigger
- Safest approach: keep messaging solely on retail product benefits

### Competitive Intelligence: Commission Rate Differentiation

| Program | First Order | Recurring Orders | Differentiator |
|---------|-------------|------------------|----------------|
| Oliabo | 25% of CV | 25% of CV (flat) | **No decay — highest in market** |
| Industry standard (Gundry, etc.) | 15-30% | 10% (drops after first order) | Standard but declining |
| Amazon Associates | 1-3% | 1-3% | No differentiation |

**Key selling point for creators:** "Most brands pay you well on the first sale, then cut your rate in half on every reorder. We don't. You earn the same 25% on every order, forever."

### Influencer Outreach Protocol

1. **Identify** targets via automated lead-scrapers in physical labor/pain niches
2. **Segment** by tier (micro/nano/practitioner)
3. **Outreach** — personalized, product-first, no MLM language
4. **Seeding** — send product kit + digital influencer kit (content guidelines, commission details)
5. **Track** in DB: contacted, sent samples, first post, customers driven, commission earned
6. **Compensate** — pure affiliate first, hybrid if creator pushes back

## Acceptance Criteria

1. DFW scouting active - names discovered in Dallas-Fort Worth 150-mile radius
2. Coverage tracking working - percentage calculated per metro area
3. Hop trigger works - automatic move when 45-65% reached
4. Enrichment pipeline connected - names flow through /home/people_enricher/ automatically
5. Automation complete - no manual intervention between hops
6. Alerting working - Telegram alerts for hop completions and service failures
7. Chamber scout rebuilt - shared scraper works for any metro area
8. Influencer outreach: Al Bladez contacted + Neil Johnson contacted + tracking active

## Key Constraints

- **Never assume hardware purpose** - always ask Brian
- **All cron jobs to system crontab** - no Hermes profile cron
- **Zero tolerance for stale pricing** - automated refresh every 6 hours
- **All price data from verified retail sources** - no unverified estimates
- **Brian labor = $0** in all build calculations
- **MEMORY.md limit: 2,200 bytes** - keep entries concise
- **One question at a time** - Brian communication preference
- **Quality over Speed** - 120s cycles, no rushing
- **Stay positive** - Don't say things are "dead" or "failed." Say "hasn't moved yet" or "we'll get it moving." Brian corrects: "Things haven't moved. That's ok, we'll get them moving."
- **Idea engine mode** - Brian's explicit direction: "I give you goals. You think, ponder, dream. All day long. All night long. Thinking. Figuring out how to keep hitting goals we are not hitting. Each day we try new ideas." This is the default operating mode - continuous idea generation for goal achievement.
- **Gemini is research assistance, not decision authority** — When Gemini output conflicts with Brian's direction, STOP and ASK Brian before making any changes, crossing items off, or altering campaign decisions. Brian's calls override Gemini recommendations. This applies to all future research cycles.

### Pitfalls

- **Got Backup is on hold** — do not start Got Backup campaign until ecosystem is ready
- **Chamber scout script missing** — the old chamber-scout.service was removed; needs rebuild as shared scraper
- **Coverage tracking table missing** — metro_coverage table needs to be created
- **Vera enrichment quality** — 0 emails found, holehe disabled, DeepSeek balance 0; needs provider swap or balance top-up
- **Lyra monitoring false positives** — service names were wrong (fixed); verify no regressions
- **Retail customer vs Brand Rep distinction** — the funnel targets retail customers ONLY. If a customer upgrades to Brand Rep, commission drops from 25% → 5% on their reorders. The sales message must emphasize "as a customer" not "as a rep."
- **CV-to-retail ratio unknown** — MRR math depends on CV per SKU. Until the internal price sheet is obtained (Zendesk: "Prima - Price, Commissionable and Qualifying Volume"), all MRR projections are estimates.

### Pipeline Data Confirmed (Aug 23, 2026)

| Pipeline | Prospects | Status |
|----------|-----------|--------|
| trafficstreemz | 4.6M | suspect |
| oliabo_nashville | 829K | suspect |
| oliabo_zoom | 4.9M | suspect |
| oliabo_edina | 122K | suspect |
| oliabo_atlanta | 739K | suspect |
| oliabo_zoom_active | 189K | suspect |
| oliabo_fresno | 1.7K | suspect |
| oliabo_followup | 12 | suspect |
| real_estate_ga_verified | 4.2K | suspect |

**Total: 6.7M+ prospects across 9 pipelines**

### ⚠️ Data Model Reality (Sep 10, 2026 — verified against live DB)

The "prospects" in these pipelines are NOT qualified Oliabo leads — the counts above are stale and the underlying data model has real bugs. Verified findings:

1. **`people.people.whatsapp` is a MISNAMED column — it holds regular phone numbers.** `npi-nashville-crawl.py` reads NPI `telephone_number` and inserts it into the `whatsapp` column (`INSERT INTO people.people (..., occupation, tags, whatsapp, extra_data)`). Any "with whatsapp" count is really "with phone." Sample values are US phones like `615-567-5750`.
2. **"Oliabo" is tagged in 3+ systems that disagree.** `people.pipelines.pipeline LIKE 'oliabo%'` (≈8.4M raw names) vs `people.people.campaign_tag='oliabo'` (537 curated) vs `people.people.source='npi_nashville_*'` (the scraper source). These are disjoint populations, not one coherent tag — before reporting any Oliabo number, state which tagging system it came from.
3. **Contact wiring is empty but contacts exist.** Every oliabo pipeline row has `email_id`/`phone_id`/`preferred_contact` = NULL, yet the linked `people.people` rows hold ~644K `primary_email` and ~199K phone numbers (in the `whatsapp` column). "Zero contactable" is only true of the pipeline linkage, not of the people. The gap is wiring, not absence.
4. **The audience is wrong-ish.** `oliabo_nashville` is NPI medical providers (physician assistants) from the National Provider Identifier registry (lead_score 55, "health/wellness pro bonus"), fed into an EVOO MLM pipeline — scrape-all, not targeted selection.

See `references/data-model-reality-2026-09.md` for exact counts, the queries used, and code-line evidence.

### 🚨 PITFALL: SuccessBrian OS as Project Management Layer

**The OS handles goals, prerequisites, and gating BEFORE other goals launch.** No campaign starts until the OS confirms prerequisites are met.

**Got Backup prerequisites (ALL must be TRUE before launch):**
1. Oliabo campaign functioning, not breaking down, hitting invite goals
2. Ecosystem scraping and LLM tools serving reliably
3. DealsDesk not breaking down, actually functioning

**Campaign sequence with gating:**
- Oliabo → Got Backup → Neumi (sequential, not parallel)
- Each phase requires the previous phase to be stable before the next launches
- The OS tracks prerequisites and blocks launch until all are satisfied

**Why this matters:** Spreading thin across multiple campaigns before any is stable is the #1 failure mode. One campaign at a time, prerequisites verified, no exceptions.

## Agent Infrastructure (Added Jul 2026)

### Oliabo Agent Fleet

The Oliabo campaign now has three specialized Hermes agents running as systemd services, forming a sequential pipeline:

| Agent | Service | Status | Role |
|-------|---------|--------|------|
| Oliabo Lead | `hermes-gateway-oliabo-lead.service` | ✅ Running | Enrichment, scouting, discovery, distributor building |
| Oliabo Followup | `hermes-gateway-oliabo-followup.service` | ✅ Running (6+ days) | Nurtures engaged prospects → customer/distributor/lost-sale |
| Oliabo Mentor | `hermes-gateway-oliabo-mentor.service` | ✅ Running (since Jul 26, 2026) | Retains customers/distributors, upsell, VIP escalation |

### Profile Locations

| Profile | Directory | Hermes Home |
|---------|-----------|-------------|
| oliabo-lead | `~/.hermes/profiles/oliabo-lead/` | `~/.hermes` |
| oliabo-followup | `~/.hermes/profiles/oliabo-followup/` | `~/.hermes-oliabo-followup` |
| oliabo-mentor | `~/.hermes/profiles/oliabo-mentor/` | `~/.hermes-oliabo-mentor` |

### Handoff Protocol

**No handoff is implicit.** Every status change must be accompanied by an explicit A2A notification.

```
Oliabo Lead → Oliabo Followup → Oliabo Mentor → Brian (VIP)
```

**Mechanism:** `successbrian_os.outbox` table (source_agent → target_agent with message_type, subject, body).

**Rules:**
1. Every pipeline status change requires an outbox message
2. Every handoff creates a task in `pipeline.tasks` with `assigned_to` set to the next agent
3. Every touchpoint is logged in `successbrian_os.engagement_events`
4. No orphan status changes — status update + outbox message must happen together

### Engagement Events Table

```sql
CREATE TABLE successbrian_os.engagement_events (
    id SERIAL PRIMARY KEY,
    person_id UUID NOT NULL REFERENCES public.people_people(person_id),
    event_type TEXT NOT NULL,  -- 'email_reply', 'zoom_attended', 'event_attended', 'purchase', 'distributor_signup'
    event_data JSONB DEFAULT '{}',
    source_agent TEXT NOT NULL,  -- 'oliabo_lead', 'oliabo_followup', 'oliabo_mentor'
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Indexes on `person_id`, `source_agent`, `created_at`.

### Pipeline Status Progression

| Status | Meaning | Triggers |
|--------|---------|----------|
| `suspect` | Initial lead | Oliabo Lead discovery |
| `prospect` | Contactable, not yet engaged | Lead qualification |
| `engaged_prospect` | Has shown engagement → Followup takes over | Email reply, Zoom attendance, event attendance |
| `customer` | Purchased → Mentor takes over | Sale completed |
| `distributor` | Signed up → Mentor takes over | Distributor signup |
| `lost_sale` | No engagement 30+ days | Followup timeout |

### A2A Routing

The A2A agent bridge (`/home/successbrian/scripts/a2a-agent-bridge.py`) now includes all three Oliabo agents:
- `oliabo-lead` (lead-enricher, host: k11-alpha)
- `oliabo-followup` (followup, host: k11-alpha)
- `oliabo-mentor` (mentor, host: k11-alpha)

Supervisors: altair, meghan-alpha, mavity-zero, supervisors.

### Pitfalls

- **HERMES_HOME required in systemd** — Setting `HERMES_PROFILE` alone does NOT work. The gateway's profile resolver only respects `HERMES_HOME` pointing to the profile directory. See `hermes-profile-management` skill for the full explanation.
- **Followup uses Gmail SMTP** (`smtp.gmail.com:465`) — same infrastructure shared by Mentor. No separate email config needed.
- **Mentor is a new service** — if it crashes, check `sudo journalctl -u hermes-gateway-oliabo-mentor.service --no-pager -n 50`.

## Related Skills

- hermes-profile-management - profile creation, systemd services, gateway lifecycle
- a2a-protocol - agent-to-agent messaging, hub registration, heartbeat/poll patterns
- agent-provisioning - bootstrapping new Hermes agents from scratch

### Support Files

| File | Purpose |
|------|---------|
| `references/oliabo-lead-directive.md` | Full directive from Brian to Oliabo Lead: geographic hopping system, DFW target, acceptance criteria, 4-week rollout plan |
| `references/premiopay-compensation-plan.md` | Verified compensation plan details: 25% L1 retail customer commission, unilevel depth, compression, quarterly pools |
| `references/retail-customer-acquisition-strategy.md` | Complete retail customer acquisition strategy: pain funnel, practitioner channel, taste test campaign, lead reactivation, gift angle, Gundry switcher. Week 1 execution plan, database schema, success metrics, open questions. |
| `references/influencer-research-log.md` | Influencer campaign intelligence: Al Bladez (#1 priority), Neil Johnson (#2, active per Brian override), parallel tradesmen targets. Contact info, outreach templates, product fit, FTC compliance, dashboard requirements. |
| `references/influencer-discovery-system.md` | System to discover 1000+ influencers across 8 niches. Niche strategy, discovery queries, database schema, scoring criteria, tier assignment, execution plan. |
| `references/influencer-discovery-100k.md` | 100K-scale automated discovery pipeline: 7 platform sources (YouTube 40K, IG/TikTok 20K, Reddit 20K, podcasts 10K, Twitter 5K, blogs 3K, datasets 2K), scoring engine, tier assignment, cron schedule, cost estimate ($0), success metrics. |
| `references/blog-empire-70.md` | 70-blog network (5 verticals × 14 countries): MLM comp plan, practitioner, health conditions, influencer monetization, coach passive income. Systeme.io + Hiro.fm dual-channel lead capture. 3,500 SEO posts, 350K monthly pageviews target, $0-700/year cost. |
| `references/decision-memory.md` | Decision hierarchy, brand positioning principles, campaign philosophy. Governing rules for how Brian/Altair make calls vs Gemini research input. |
| `references/data-model-reality-2026-09.md` | Verified data-model reality: `whatsapp` column = phone numbers (misnamed), tagging systems that disagree (pipeline 8.4M vs campaign_tag 537), empty pipeline contact wiring vs existing emails/phones, and people_unified query-performance gotchas. |