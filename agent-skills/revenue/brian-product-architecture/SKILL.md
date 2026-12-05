---
name: brian-product-architecture
description: "Use when Brian says 'skin' or 'multiple streams of income'."
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brian's Product Architecture

## The Two-Layer Model (hard clarification from Meghan, Jul 12 2026)

Brian's products split into two layers:

**Layer A — SKINS (branded storefronts, third-party engine underneath)**
A "skin" is a branded membership site sitting on a third-party multi-income-stream MLM engine (Systeme.io / Hiro.fm style). Brian owns the brand, the customer relationships, the content, the branding — NOT the engine. The engine handles the income streams; the skin just has to feel right and pull the right crowd.

**Layer B — FLOW SUITE (Brian's actual code/IP)**
ContactFlowCRM, BannerFlowMGR, SocialFlowMGR, AgentFlowAI — real SaaS products Brian built on his own infra.

**How they connect:** skins feed leads → FLOW suite. Someone joins CryptoStreemz → becomes a lead → ContactFlowCRM → upsold BannerFlowMGR / AgentFlowAI.

## The Skins

| Skin | Niche |
|------|-------|
| CryptoStreemz | crypto (streaming / charts / signals / community) |
| AegeanVedaFlow | Mediterranean wellness (ancient wisdom + health) |
| WebinarBiz | webinar (may be dropped) |
| **RuralFreezePrep.com** | **MT/ID/WY rural winter mechanical resilience + WH staging** |

## Naming DNA (the pattern — reuse it)

Brian's skin/product names = **[niche hook] + [energy word]**, stylized:
- "Streemz" = streams, z-for-s flourish ("multiple streams of income" baked in)
- "Flow" = motion / abundance
- "Biz" = business
- Veda / Aegean = vibe / geographic flavor

**When he asks for a new name:** do NOT give one name — fire a pile of candidates following this DNA. Get the niche + the one-sentence pitch FIRST. (He's doing this Aug 14, 2026 with a new skin.)

## Income-Stream Pillars (the "multiple streams of income" bundle)

A membership skin bundles several income streams. Known anchors:

1. **GotBackup** — $9.97/mo for 6TB cloud backup (3x Google Drive's 2TB/$9.99). Recurring-sub value anchor.
2. **Oliabo** — health/wellness (EVOO olive oil, PRIMA supplements). Physical consumables.
3. **GottaHaveTraffic** — marketing / traffic / lead flow.
4. **Wealth** — the natural 4th pillar (money / finance / investing). The first three cover Security, Health, Promotion — none cover MONEY, despite the model being called "multiple streams of *income*."

Classic full bundle: **Health + Wealth + Protection + Promotion.**

## Standalone Products & Projects (context)

- **Standalone:** DealsDesk (deal-flipping SaaS, most developed), GotBackup, Mobile Home Deal Engine, VextorGrid, DoughDiamonds (game), SparkyAI (partial IP).
- **Projects/portfolio:** ClassKrush, TriviaKrush, SmartLink, BannerBedlam (banner engine for advertisers/publishers — code reused by BannerFlowMGR), Civitas family (3+ sites), NovusFere (dating + social + streaming), ChoozPoll, Texit Coin / Iskander (MLM).
- **Active Build (Aug 29):** RuralFreezePrep.com — MT/ID/WY regional content + WH pre-order funnel. See `references/regional-wh-preorder-model.md`.

## Skin Entry Models (Critical Distinction — Aug 23, 2026)

| Skin | Entry Model | Prerequisites | Free Component |
|------|-------------|---------------|----------------|
| **TrafficStreemz** | "Free with purchase" | GottaHaveTraffic ($25-125/mo) + GotBackup ($9.97/mo) | 90-day ContactFlowCRM trial |
| **CryptoStreemz** | **True freemium** | **NONE** | Full platform + 90-day CFCRM trial |

**TrafficStreemz = lead gen for GHT + GotBackup.** The "free" is ContactFlowCRM trial gated behind paid prerequisites.
**CryptoStreemz = true freemium.** No prerequisites. Free affiliate account + CFCRM trial.

---

## Shared Trial Engine: ContactFlowCRM

**Both skins provision 90-day ContactFlowCRM trials** via shared engine:

| Component | Status |
|-----------|--------|
| PostgreSQL tables (7) | Created in `ecosystem_central` |
| N8N workflow: `provision_cfcrm_trial(system, user_id)` | Designed |
| Agent: `contactflowcrm` (port 18086) | Hermes profile created |
| Specialists managed: Coder, QA, Marketing Researcher | Defined in SOUL.md |

---

## Income-Stream Pillars (Updated)

Classic full bundle: **Health + Wealth + Protection + Promotion**

| Pillar | Product | Model | Notes |
|--------|---------|-------|-------|
| Protection | GotBackup | $9.97/mo, 6TB cloud | Recurring anchor |
| Health | Oliabo | EVOO + Prima $110/mo | Physical consumables |
| Promotion | GottaHaveTraffic | $25 or $125/mo | Traffic / marketing hits |
| **Wealth** | **Crypto/Forex Education** | Webinars + investing content | **NEW — Brian's own trading knowledge as content** |

**Platform Partner:** Systeme.io (40% recurring, funnel/email engine)
**Brian's Own SaaS (upsell):** ContactFlowCRM ($19-24/mo, free w/ TrafficStreemz trial)

---

## Pitfalls

- Don't conflate skins with FLOW suite. Skins = storefronts on a third-party engine (Brian owns brand only). FLOW suite = his code/IP.
- Don't call a skin a "product" — Meghan corrected this (Jul 12). They're branded front-ends.
- `sb_os.public` = stale CryptoStreemz-era app (3 MLM streams) — ignore it.
- **TrafficStreemz has NO free trial** — the "free" is CFCRM trial gated behind GHT + GotBackup.
- **CryptoStreemz = true freemium** — no prerequisites, free affiliate tier + CFCRM trial.
- Both skins use shared CFCRM trial engine — zero downtime required.
