---
name: skin-brand-architecture
description: Deploy MLM skins (CryptoStreemz) — naming, infra, intel.
tags: [skin, brand, architecture, mlm, membership, naming, deployment, competitive-intel]
related_skills: [oliabo-campaign, content-strategy-aug2026, anythingllm-workspace-health, devops/hermes-profile-management]
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Skin Brand Architecture — Brian's MLM Skin Pattern

## Overview

Brian builds **branded membership sites ("skins")** that sit on a third-party multi-income-stream engine (Systeme.io / Hiro.fm style). The skins are storefronts — Brian owns the brand, customer relationships, content, and branding. The engine underneath is third-party.

Each skin:
- Has a clever name with **"Streemz" DNA** (CryptoStreemz, AegeanVedaFlow, TrafficStreemz)
- Charges a monthly fee ($30/mo for TrafficStreemz, no free tier)
- Bundles 3-4 affiliate income streams (GotBackup, Oliabo, GottaHaveTraffic, Le-Vel)
- Provides a **funnel site** that the traffic source drives hits to
- Includes **community** (2x weekly Zoom) and **content** (2x/mo investing webinars)
- Feeds leads into the **FLOW suite** (ContactFlowCRM, BannerFlowMGR, etc.) — Brian's actual IP

## Naming Convention

**Pattern:** `[Niche Hook] + [Energy Word]` with **"ee" + "z" lettering** in "Streemz"

| Skin | Niche | Energy Word | Status |
|------|-------|-------------|--------|
| CryptoStreemz | Crypto | Streemz (streams) | Pre-launch |
| AegeanVedaFlow | Wellness | Flow | Active |
| TrafficStreemz | Traffic/Income | Streemz | **Building** |

**Rules:**
- "Streemz" = "streams" respelled → signals "multiple streams of income"
- The "ee" + "z" IS the brand flair — don't respell the first word (TrafficStreemz, not TraefikStreemz)
- Domain must be clean .com available
- Name should feel like a **system**, not a club or product

## Architecture: The Five-Layer Stack

```
LAYER ZERO (GotBackup) — permanent core infrastructure under ALL skins
SKIN (TrafficStreemz.com) — $30/mo, no free tier
  • Brand, community, content, funnel
TRAFFIC SOURCE (GottaHaveTraffic) — commodity, swappable
  • 250 clicks/$25, safelist/click-exchange, incentivized
INCOME STREAMS (affiliate)
  1. GotBackup ($9.97/mo)  — data protection [Layer Zero core]
  2. Oliabo ($110/mo)      — health/wellness (EVOO + Prima)
  3. GottaHaveTraffic      — traffic (also the fuel)
  4. Le-Vel                — thrive/supplements
FLOW SUITE (Brian's IP) — upsell path
  • ContactFlowCRM → BannerFlowMGR → SocialFlowMGR
```

## Infrastructure Deployment Checklist

For each new skin:

### 1. AnythingLLM Workspace
```sql
INSERT INTO workspaces (name, slug, vectorTag, openAiTemp, openAiHistory, 
  openAiPrompt, chatModel, topN, chatMode, chatProvider, agentModel, 
  agentProvider, queryRefusalResponse, vectorSearchMode)
VALUES ('SkinName', 'skinname', 'skinname', 0.7, 20, 
  'Skin description...', 'gpt-4o', 4, 'chat', 'openai', 'gpt-4o', 
  'openai', 'I cannot answer...', 'default');
```

### 2. PostgreSQL Tables

#### Lead Capture Tables (ecosystem_central database)
For initial lead capture and skin-specific data:
```sql
-- TrafficStreemz leads table
CREATE TABLE public.trafficstreemz (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  person_id BIGINT,  -- FK to people_unified.people.id (loose reference)
  ght_status VARCHAR(20) DEFAULT 'pending',
  gotbackup_status VARCHAR(20) DEFAULT 'pending',
  oliabo_status VARCHAR(20) DEFAULT 'pending',
  systemeio_status VARCHAR(20) DEFAULT 'pending',
  contactflow_status VARCHAR(20) DEFAULT 'pending',
  pool_filter_tags TEXT[],  -- Source tracking (e.g., '{facebook_ad}')
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- CryptoStreemz leads table (identical structure)
CREATE TABLE public.cryptostreemz (
  LIKE public.trafficstreemz INCLUDING ALL
);
```

#### Membership Tables (blog_manager schema)
For paid members and engagement tracking:
```sql
CREATE TABLE blog_manager.skinname (
  id SERIAL PRIMARY KEY,
  member_id UUID DEFAULT gen_random_uuid(),
  email VARCHAR(255) UNIQUE NOT NULL,
  membership_tier VARCHAR(50) DEFAULT 'SkinName_30',
  membership_status VARCHAR(50) DEFAULT 'active',
  stripe_customer_id VARCHAR(100),
  stripe_subscription_id VARCHAR(100),
  joined_at TIMESTAMPTZ DEFAULT NOW(),
  cancelled_at TIMESTAMPTZ,
  traffic_source VARCHAR(100),
  ght_member_id VARCHAR(100),
  traffic_clicks_purchased INTEGER DEFAULT 0,
  traffic_clicks_delivered INTEGER DEFAULT 0,
  funnel_page_views INTEGER DEFAULT 0,
  funnel_optins INTEGER DEFAULT 0,
  funnel_conversions INTEGER DEFAULT 0,
  engagement_score INTEGER DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_skinname_email ON blog_manager.skinname(email);
CREATE INDEX idx_skinname_status ON blog_manager.skinname(membership_status);
```

### 3. Competitive Intelligence Document
Add to ContactFlowCRM workspace with metadata:
```json
{
  "section": "competitor-[name]",
  "type": "competitive-intel",
  "product": "contactflowcrm",
  "competitor": "[Competitor Name]",
  "tags": ["competitor-analysis", "network-marketing", "crm", "positioning"]
}
```

## Competitive Positioning Framework

When researching competitors (e.g., SAGA for ContactFlowCRM):

### What to Capture
1. **Full feature breakdown** — don't assume; verify by scraping
2. **Why their positioning works** — credibility anchors, language, trial structure
3. **10 specific gaps** where your product can win
4. **Strategic positioning matrix** — side-by-side comparison
5. **"Kill shot" features** they can't easily copy (ecosystem integration, verticalization, etc.)
6. **Phased roadmap** priorities
7. **Marketing angles/headlines** for comparison pages
8. **Intel gaps** needing human verification

### ContactFlowCRM vs SAGA Example
| Dimension | SAGA | ContactFlowCRM Target |
|-----------|------|----------------------|
| Core Promise | Daily system for consistency | Funnel intelligence for ROI |
| Funnel Pages | Generic templates | Skin-specific, A/B tested |
| Analytics | Pipeline + activity | Funnel ROI, traffic attribution |
| Traffic | None (BYOT) | Native TrafficStreemz integration |
| Education | Daily tasks only | CRM + investing education |
| Email | Built-in (opaque) | BYO provider, full tracking |
| Pricing | ~$30/mo flat | Tiered: Free/$19/$39/$0 w/ skin |

## Existing Scaffold — Check Before Building (Aug 24, 2026)

Skins are often scaffolded ahead of time and left empty/drifted. Before building a
skin funnel, inventory what already exists so you extend it instead of re-deriving:

- Generic funnel spec + state machine: `ecosystem_central.public.funnels` /
  `funnel_steps` / `funnel_entries` (columns ready, often 0 rows). `funnel_steps.configuration`
  (jsonb) is the per-step spec; `funnel_entries` tracks lead position (`current_step`).
- Skin membership table: `blog_manager.<skin>` (membership/engagement columns).
- Trial funnel table: `public.<skin>` (trial_start/end, per-product statuses, `person_id`, `converted`).
- Skin codebase: `/home/successbrian/<skin>/` (Python + psycopg2 → ecosystem_central).

**Pitfall — verify code columns match table schema.** TrafficStreemz `trials.py`
writes `trial_status`/`trial_started_at`/`trial_ends_at`/`trial_converted_at` to
`blog_manager.trafficstreemz`, but those columns don't exist there (the table has
`membership_status`, `joined_at`, per-product `*_status`, `webinars_attended`...) —
the state machine throws at runtime. `app.py` was a 13-line "bootstrap OK" stub.
Treat "DESIGN COMPLETE — ready for build" spec docs as design-only, not implemented:
confirm against the live schema and row counts before wiring anything on top.

## Skin → Product Affiliations (do NOT cross-map)
- **TrafficStreemz** → Zilara ONLY (Paula Scarcella owns Zilara, NOT Morton family)
- **AegeanVedaFlow** → Oliabo (Morton family — Gordon & Joe Morton, also founded Xango) + Neumi (independent company, NOT Morton, NOT Oliabo, NOT Zilara)
- **CryptoStreemz** → Crypto education content, NOT a crypto product
- GotBackup = Layer Zero (permanent core under ALL skins)
- Oliabo is NOT related to TrafficStreemz in any way

> **PITFALL — Most dangerous confusion:** Oliabo ≠ Zilara. Different owners, different companies, different skins. Zilara is Paula Scarcella's (in TrafficStreemz). Oliabo is Morton family (in AegeanVedaFlow). Never pair them. Never swap their skin assignments.

## Product Ownership Map

| Product | Owner | In Which Skin(s) | Notes |
|---------|-------|-------------------|-------|
| Zilara | Paula Scarcella | TrafficStreemz ONLY | Botanical wellness, essential oils |
| Oliabo | Morton family (Gordon, Joe + others) | AegeanVedaFlow | EVOO + Prima $110/mo. Founders also founded Xango (mangosteen MLM, 2002, acquired by Zija 2017) |
| Neumi | Independent company | AegeanVedaFlow | Wellness/skincare. NOT Morton, NOT Oliabo, NOT Zilara |
| GotBackup | Third-party | Layer Zero — ALL skins | Permanent core infrastructure |
| GottaHaveTraffic | Third-party | Standalone traffic source | Swappable commodity |
| Le-Vel | Third-party | Standalone | Thrive supplements |
| Legacy Builder | Third-party | TBD | 5th income stream |

## Income Stream Licensing (CORRECTED Sep 11, 2026)
- **NOT selling licenses** on CryptoStreemz or any marketing skin
- Skins are branded storefronts / marketing vehicles — not licensable products
- CryptoStreemz stays a skin (freemium entry, affiliate streams, community) — NOT a SKU

## Red Lines

- **NEVER** bundle DealsDesk or $995 AI hardware into skins — those are core IP, stay separate
- **NEVER** assume competitor features — always verify by scraping
- **ALWAYS** keep traffic source as commodity/swappable (not the brand identity)
- **ALWAYS** use "Streemz" lettering consistently across skins
- **ALWAYS** verify lead capture mechanism works before launching traffic to a skin
- **Questioning discipline:** When mapping or organizing income streams, work from known facts (skill reference files, memory) first. Ask easy, one-at-a-time questions to fill gaps — never ask Brian to "drop everything and research." If confused, say so and ask targeted questions — don't request broad research dumps.
- **NOT selling licenses** on any skin (CryptoStreemz, TrafficStreemz, AegeanVedaFlow). Skins are marketing vehicles — not licensable products.

## Support Files

- `references/saga-competitive-intel.md` — Detailed SAGA analysis for ContactFlowCRM positioning
- `references/skin-deployment-checklist.md` — Step-by-step for new skin launch
- `references/skin-lead-capture-architecture.md` — Unified lead storage design for TrafficStreemz & CryptoStreemz
- `templates/skin-postgresql-table.sql` — Template for blog_manager skin table
- `templates/skin-anythingllm-insert.sql` — Template for AnythingLLM workspace creation