---
name: seo-blog-management
description: Manage SEO blog content using a 100-point scoring matrix (SVI + SDV + AEOI + MAP), 5 category clusters, and a phased 6-month execution blueprint. Covers topic scoring, cluster management, publish queue scheduling, AEO optimization, and performance tracking via blog_manager schema on ecosystem_central.
version: 1.0.0
author: Altair / SuccessBrianOS
tags: [seo, blog, scoring, aeo, content-management, hosting]
related_skills: [dealsdesk-build-system, deep-research-methodology, ecosystem-orchestration]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SEO Blog Management

Manage SEO blog content using a structured 100-point scoring matrix, 5 category clusters, and a phased 6-month execution blueprint. No paid keyword tools required.

## Reference Files

- `references/scoring-matrix.md` — Detailed scoring component definitions, cluster mapping, phase assignment, and KPI targets
- `references/consolidation-workflow.md` — Blog cluster deduplication and consolidation procedure, including Brian's specific corrections

## The 100-Point Scoring Matrix

**IMPORTANT — This matrix is for blog TOPIC scoring, NOT domain name selection.**
Domain vetting is conversational (Brian + Altair discuss, capture pros/cons, then decide). See `domain-vetting` skill for the domain selection workflow. Once a domain is chosen, use this 100-point matrix to score the TOPICS that domain will cover.

Every prospective blog topic is scored across four components:

**Total Score = SVI (35) + SDV (30) + AEOI (20) + MAP (15)**

| Component | Max | What It Measures |
|-----------|-----|------------------|
| **SVI** (SERP Vulnerability Index) | 35 | 35 pts: Top 3 Google results are Reddit/GitHub/forums. 20 pts: Generic blogs >12mo old. 0 pts: Major tech outlets cover it. |
| **SDV** (Search Demand Velocity) | 30 | 30 pts: Driven by recent model drops/hardware releases. 15 pts: Evergreen guides. 5 pts: Static theoretical concepts. |
| **AEOI** (AEO Index) | 20 | 20 pts: Structured Markdown table or step-by-step code/setup. 10 pts: Extensive subjective opinion. 0 pts: Simple factual answer. |
| **MAP** (Monetization Alignment) | 15 | 15 pts: Direct affiliate link opportunity. 5 pts: Indirect brand value. 0 pts: No monetization path. |

**Approval threshold: 75/100** — topics scoring below 75 are rejected.

## Deduplication Audit Workflow

When generating blog clusters, always check for duplicates before inserting into the database. Use `blog_manager.py clusters` to list existing clusters, then compare new ideas against existing ones by keyword overlap, affiliate program overlap, and topic similarity. Remove duplicates and consolidate sub-topics into single sites.

### Consolidation Procedure

When duplicates are found, follow this exact workflow:

1. **Identify the primary cluster** — keep the one with the highest visitor target or the most comprehensive description
2. **Merge ideas** — use `UPDATE blog_manager.ideas SET cluster_id = <primary_id> WHERE cluster_id = <duplicate_id>` to move all SEO phrases to the primary cluster
3. **Delete the duplicate cluster** — `DELETE FROM blog_manager.topic_clusters WHERE cluster_keyword = '<duplicate_keyword>'` (must be done after moving ideas due to foreign key constraint)
4. **Regenerate replacements** — for each duplicate removed, generate a genuinely unique blog cluster that covers a different ecosystem area or topic angle
5. **Verify count** — `SELECT COUNT(*) FROM blog_manager.topic_clusters` should return 100 after all consolidations

**Pitfall:** Do NOT create multiple blogs for the same brand/site. One site = one blog cluster. Consolidate sub-topics into a single site with multiple SEO phrases covering different angles. Brian explicitly corrected these specific duplicates:

- **AegeanVedaFlow is 1 site** — not two. It covers the all-in club ($30/mo), glutathione (Neumi nutriswish + Oliabo prima synergy), and cross-promotion with Le-Vel MyFresh Meals and Google Pixel/wearables.
- **systeme.io is 1 site** — not two. Consolidate all systeme.io sub-topics into one cluster.
- **Driving Dollars Digest is 1 blog** — not six. Consolidate all finance sub-topics (forex, options, crypto, real estate, community) into one cluster.
- **CampassOrbit is 1 site about college communities** — NOT AI/hardware. It covers apartments near campuses, jobs, alumni networks, community forums, student life.
- **Oliabo PRIMA/EVOO deep dives are articles** — not separate blogs. They belong as ongoing articles under the Oliabo Community blog cluster.
- **Oliabo EVOO Autoship Strategy** — removed. Not a separate blog.
- **Bundle Scout** — Brian is not good at bundle scouting yet. Do not create blogs for topics Brian has not demonstrated expertise in.
- **Send Coordinator, Meggsn, GBU Onboarding, Memoryplace** — generic topics with no ecosystem connection. Every blog must tie to Brian's ecosystem or his personal journey.
- **Workerbee 1-4, Compass Orbit** — generic agent/platform blogs that don't improve the ecosystem. Remove or consolidate.
- **Mavity** is a Hermes Agent (watchdog/orchestration), NOT a blog topic. It does not appear in the blog portfolio. When documents say "system" in the context of Mavity, they mean **SuccessBrianOS**, the platform Brian built to replace PaperclipOS.
- **Workerbee 1-4** are Hermes/internal agents, not blogs. Remove from portfolio entirely.
- **Le-Vel** is the correct spelling. Always use `Le-Vel`, never `Le-Val`, in cluster names, blog titles, affiliate mappings, and documentation.
- **Neumi should be 1 entry** — not 4. Neumi Nutriswish deep dive, Neumi Complete Guide, Neumi Nutriswish Autoship, and Neumi Glutathione Health & Wellness are all sub-topics of one Neumi cluster.
- **Le-Vel should be 1 entry** — not 4. MyFresh Meals, Products, Wellness, and Complete Ecosystem are sub-topics of one Le-Vel cluster.
- **Got Backup should be 1 entry** — not 4. Data Protection, Deep Dive, Onboarding, and Knowledge Management are sub-topics of one Got Backup cluster.
- **Brian Lathe personal story should be 1 entry** — not 3. AI Journey, Hardware Journey, and 5 Deaths Journey are all part of one personal story cluster.
- **CryptoStreemz should be 1 entry** — not 4. Signals, Analytics, Platform Deep Dive, and Trading Education are sub-topics of one CryptoStreemz cluster.
- **Driving Dollars Digest should be 1 entry** — not 3. Complete Guide, Personal Finance & Investing, and the raw entry are all the same blog.
- **All-In Club is the same as AegeanVedaFlow** — the all-in club concept IS the AegeanVedaFlow site. Do not create a separate All-In Club cluster.
- **Systeme.io should be 1 entry** — not 2. All-in MLM Platform and Complete All-in-One Guide are the same blog.
- **Le-Vel MyFresh Meals should be 1 entry** — not 2. Deep Dive and Health & Nutrition are the same cluster.
- **Brian Lathe - The 5 Deaths Journey** — Brian has a personal journey including dying 5 times. This is a powerful personal story angle for the personal journey blog.
- **Future of Internet Messaging - Beyond WhatsApp** — Brian uses WhatsApp primarily and has ideas about the future of internet messaging. This is a valid blog topic.
- **CampassOrbit sub-topics** (Housing, Jobs, Alumni, Campus Guide, Forum, Student Life, Community) — all part of one CampassOrbit site. Sub-topics become SEO phrases within that cluster, not separate clusters.

**Pitfall:** Before adding a new blog cluster, check if an existing cluster already covers the same topic, affiliate program, or ecosystem area. If yes, consolidate or skip. Only add genuinely unique clusters that improve the ecosystem.

**Pitfall:** Do NOT create blogs for topics Brian is not good at or does not care about (e.g., Bundle Scout). Ask Brian before adding a new blog cluster.

**Pitfall:** Do NOT create blogs for generic/unclear topics with no clear ecosystem connection (e.g., Send Coordinator, Meggsn). Every blog must tie to Brian's ecosystem or his personal journey.

**Rule:** Before adding a new blog cluster, check if an existing cluster already covers the same topic, affiliate program, or ecosystem area. If yes, consolidate or skip. Only add genuinely unique clusters that improve the ecosystem.

**Rule:** No blog stays in the portfolio below its minimum viable scale. If the bar is 50K/mo uniques, then sub-threshold blogs should be merged, killed, or rebuilt, not kept forever because they already exist.

## Portfolio Scale Floor (Sep 1 2026)

Brian's standard for the blog fleet when running more than 100 blogs is **50,000 monthly unique page views per blog minimum**. Below that floor, a blog is overhead, not an asset.

**Kill/merge signals:**
- Below 50K/mo uniques AND not climbing 20%+ month-over-month
- 12+ months old with flat/declining traffic
- Hobby or content-farm niche with no affiliate/revenue connection to Brian's ecosystem
- Generic tool/agent docs presented as standalone blogs instead of subpages or articles within a primary cluster

**Keep even if under 50K/mo ONLY when all of these are true:**
- It has a credible path to 50K/mo within 2-3 months based on ranking velocity, niche demand, and content pipeline
- It is profitable at its current size, not just a traffic vanity metric
- It has an existing domain, backlink profile, or audience asset that would be lost by killing it

**Primary consolidation targets under this floor:**
- Generic health/wellness sub-topics without an Oliabo/Le-Vel/Neumi revenue hook → merge into 1-2 wellness clusters tied to actual affiliate programs
- CampassOrbit splits → one campus-community blog
- Got Backup, Driving Dollars Digest, CryptoStreemz sub-topics → one cluster each, not separate blogs
- Bare infrastructure/tooling topics without monetization → articles inside the AI Workflows or DealsDesk hardware clusters, not standalone properties
- Generic agent docs masquerading as blogs → kill or fold into an existing cluster. Mavity is a Hermes Agent, not a blog topic. Workerbee 1-4 are agents, not blogs
- **Brian-owned projects with real external search demand and affiliate paths** (ContactFlowCRM, BannerFlowMgr, SocialFlowMgr, Systeme.io, FlexiFunnels, Hiro.fm, ClientForceIO.ai) → keep as platform-deep-dive blogs, do NOT merge into generic "Business Stack"

## 14 Category Clusters (Aug 2026 — deduplicated to 100 unique blogs)

The original 5 clusters have been expanded and deduplicated to 100 unique blog clusters. Each cluster has 1-3 blogs with unique SEO phrase pools (20-75 phrases each). All 100 blogs target 150K monthly visitors each.

### Core Ecosystem Blogs (14 primary clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 1 | Oliabo | Community, Prima autoship, EVOO wellness, product line |
| 2 | Got Backup | Data protection, onboarding, knowledge management |
| 3 | Le-Vel | MyFresh meals, product line, wellness |
| 4 | Neumi | Glutathione health, nutriswish |
| 5 | AegeanVedaFlow | Glutathione community, all-in club, $30/mo membership |
| 6 | Millionaire Man Cave | Wealth building, lifestyle, mindset |
| 7 | Network Marketing | MLM strategies, cross-platform, community |
| 8 | DealsDesk Hardware + AI Infrastructure | AI builds, hardware, chip selection |
| 9 | AI Workflows | n8n, AnythingLLM, A2A hub, OpenClaw, Hermes, Python, PostgreSQL |
| 10 | Crypto/Finance | Driving Dollars Digest — stocks, options, forex, liens |
| 11 | Tools/Software (Systeme.io) | CRM, blogging, courses, automation, affiliate |
| 12 | Personal Finance (Driving Dollars) | Complete personal finance guide |
| 13 | Vibe Coding | Micro-SaaS, AI-assisted building |
| 14 | CampassOrbit | College/university communities, apartments, jobs |

### Personal & Journey Blogs (4 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 15 | Brian's AI & Hardware Journey | Personal story of AI journey, hardware building, lessons |
| 16 | Fix & Flip Hardware | Brian's guide to finding deals, server building |
| 17 | Google Pixel & Wearables | Brian's picks for Pixel phones and watches |
| 18 | Affiliate Business Stack | Brian's complete affiliate stack |

### Platform Deep Dives (10+ clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 19 | n8n Automation | Complete guide to workflow automation |
| 20 | AnythingLLM | Local AI document processing, RAG, vector database |
| 21 | OpenClaw | AI agent gateway & management |
| 22 | Hermes Agent | AI agent framework, profiles, configuration |
| 23 | A2A Hub | Multi-agent communication protocol |
| 24 | Kilo Code Gateway | AI model routing, selection, configuration |
| 25 | ContactFlowCRM | CRM platform deep dive |
| 26 | BannerFlowMgr | Banner & ad management |
| 27 | SocialFlowMgr | Social media management |
| 28 | FlexiFunnels | Funnel builder |
| 29 | Hiro.fm | AI voice & audio |
| 30 | ClientForceIO.ai | AI client management |
| 31 | Telegram Bot Ecosystem | Brian's communication stack |

### Finance & Trading (6 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 33 | CryptoStreemz | Crypto trading platform, signals, analytics |
| 34 | Crypto Trading Education | Learn crypto trading |
| 35 | Trading Bot | Automated crypto & forex trading |
| 36 | Options Trading Scout | Find best options deals |
| 37 | Tax Liens | Tax lien investing guide |
| 38 | Real Estate | Intel, leads, investing opportunities |

### Health & Wellness (8 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 39 | Wellness Technology | Health gadgets, tracking, innovation |
| 40 | Fitness Training | Science-based workouts |
| 41 | Home Gym Equipment | Build your home gym |
| 42 | Functional Medicine | Root cause health |
| 43 | Gut Health | Microbiome & digestive wellness |
| 44 | Mental Health | Wellness & emotional balance |
| 45 | Sleep Optimization | Better sleep science |
| 46 | Nutrition Supplements | Evidence-based guide |
| 47 | Blood Sugar Scout | Glucose monitoring & health |
| 48 | Preventive Health | Stay ahead of disease |
| 49 | Recovery Tools | Optimize your recovery |
| 50 | Stress Management | Find your calm |
| 51 | Weight Loss Programs | Science-based approaches |

### Infrastructure & Integration (6 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 52 | PostgreSQL | Database for AI workflows |
| 53 | Python | AI automation scripting |
| 54 | Webhook & API Integration | Complete guide |
| 55 | Ecosystem Integration | Connecting all Brian's tools |
| 56 | Server Building | Brian's server & rack expertise |
| 57 | AI Hardware Ecosystem | Builds, mining & infrastructure combined |

### Communication & Messaging (2 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 58 | WhatsApp & Future Messaging | Brian's vision for internet messaging |
| 59 | Telegram Bot Ecosystem | Brian's communication stack |

### Business & Marketing Tools (10 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 60 | Business Stack | ContactFlowCRM & marketing tools |
| 61 | Systeme.io | Complete all-in-one guide |
| 62 | Affiliate Business Stack | Brian's complete affiliate stack |
| 63 | Dead MLM | Avoid MLM scams & find legitimate opportunities |
| 64 | MunchEye | Affiliate launch calendar & insights |
| 65 | MyLeadGenSecret | Lead generation secrets |
| 66 | Revenue VP | Revenue optimization & management |
| 67 | Vera Enrichment | People & business intelligence |
| 68 | Social Media Scout | Content & audience insights |
| 69 | Webinar Scout | Online events & lead generation |

### Niche & Additional (10+ clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 70 | Deal Flipping | Find & flip deals for profit |
| 71 | Deal Desk Insider | Premium deal access |
| 72 | All In Club | Membership strategy & growth |
| 73 | Driving Dollars Digest | Complete personal finance guide |
| 74 | Oliabo Complete Product Line | Every product explained |
| 75 | Neumi Complete Guide | Complete glutathione wellness guide |
| 76 | Le-Vel Complete Ecosystem | MyFresh meals & products |
| 77 | Got Backup Deep Dive | Data protection deep dive |
| 78 | Got Backup Onboarding | Get started with data protection |
| 79 | Got Backup Knowledge Management | Knowledge management & data organization |
| 80 | Neumi Nutriswish Deep Dive | Glutathione supplement deep dive |
| 81 | Oliabo EVOO Autoship | Recurring revenue strategy |
| 82 | Neumi Nutriswish Autoship | Recurring revenue strategy |
| 83 | All-In Club Membership | Membership strategy & growth |
| 84 | Google Pixel & Wearables | Brian's picks |
| 85 | Fix & Flip Hardware | Brian's guide to finding deals |
| 86 | Server Building Guide | Brian's server & rack expertise |
| 87 | Brian's 5 Deaths Journey | Personal recovery story |
| 88 | Future of Internet Messaging | Beyond WhatsApp |
| 89 | CryptoStreemz Platform Deep Dive | Crypto trading platform deep dive |
| 90 | CryptoStreemz Analytics | Deep market analysis |
| 91 | ContactFlowCRM Enterprise | Scale your CRM |
| 92 | ContactFlowCRM Training | Master your CRM |
| 93 | Business Stack Tools | Complete toolkit review |
| 94 | Driving Dollars Digest Advanced Forex | Advanced forex strategies |
| 95 | Driving Dollars Digest Advanced Options | Advanced options strategies |
| 96 | Driving Dollars Digest Community | Financial network |
| 97 | Driving Dollars Digest Crypto | Crypto & digital assets |
| 98 | Driving Dollars Digest Real Estate | Real estate investing |
| 99 | CampassOrbit Housing | Apartments near campus |
| 100 | CampassOrbit Jobs | Employment near universities |

**Total: 100 unique blogs** across 100+ consolidated clusters, each with unique SEO phrase pools targeting 150K monthly visitors.

## Database Schema (blog_manager)

Located on `ecosystem_central`, schema `blog_manager`:

- `ideas` — Blog ideas with full scoring (svi, sdv, aeoi, map, total_score, cluster_id, phase, priority_rank)
- `topic_clusters` — 14 category clusters with names and descriptions (expanded from 5)
- `keywords` — SEO keyword data per idea
- `content_calendar` — Staggered publish schedule
- `cluster_ideas` — Mapping of ideas to clusters
- `idea_sources` — Source tracking (Gemini Pro, keyword research, competitor analysis, etc.)
- `idea_source_map` — Mapping sources to ideas
- `performance` — Per-post traffic/revenue metrics after publishing
- `management_log` — Full audit trail of all actions

## 100-Blog Deduplicated Mapping (Aug 2026)

The original 5 clusters have been expanded and deduplicated to 100 unique blog clusters. Each cluster has 1-3 blogs with unique SEO phrase pools (20-75 phrases each). All 100 blogs target 150K monthly visitors each.

### Core Ecosystem Blogs (14 primary clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 1 | Oliabo | Community, Prima autoship, EVOO wellness, product line |
| 2 | Got Backup | Data protection, onboarding, knowledge management |
| 3 | Le-Vel | MyFresh meals, product line, wellness |
| 4 | Neumi | Glutathione health, nutriswish |
| 5 | AegeanVedaFlow | Glutathione community, all-in club, $30/mo membership |
| 6 | Millionaire Man Cave | Wealth building, lifestyle, mindset |
| 7 | Network Marketing | MLM strategies, cross-platform, community |
| 8 | DealsDesk Hardware + AI Infrastructure | AI builds, hardware, chip selection |
| 9 | AI Workflows | n8n, AnythingLLM, A2A hub, OpenClaw, Hermes, Python, PostgreSQL |
| 10 | Crypto/Finance | Driving Dollars Digest — stocks, options, forex, liens |
| 11 | Tools/Software (Systeme.io) | CRM, blogging, courses, automation, affiliate |
| 12 | Personal Finance (Driving Dollars) | Complete personal finance guide |
| 13 | Vibe Coding | Micro-SaaS, AI-assisted building |
| 14 | CampassOrbit | College/university communities, apartments, jobs |

### Personal & Journey Blogs (4 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 15 | Brian's AI & Hardware Journey | Personal story of AI journey, hardware building, lessons |
| 16 | Fix & Flip Hardware | Brian's guide to finding deals, server building |
| 17 | Google Pixel & Wearables | Brian's picks for Pixel phones and watches |
| 18 | Affiliate Business Stack | Brian's complete affiliate stack |

### Platform Deep Dives (10+ clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 19 | n8n Automation | Complete guide to workflow automation |
| 20 | AnythingLLM | Local AI document processing, RAG, vector database |
| 21 | OpenClaw | AI agent gateway & management |
| 22 | Hermes Agent | AI agent framework, profiles, configuration |
| 23 | A2A Hub | Multi-agent communication protocol |
| 24 | Kilo Code Gateway | AI model routing, selection, configuration |
| 25 | ContactFlowCRM | CRM platform deep dive |
| 26 | BannerFlowMgr | Banner & ad management |
| 27 | SocialFlowMgr | Social media management |
| 28 | FlexiFunnels | Funnel builder |
| 29 | Hiro.fm | AI voice & audio |
| 30 | ClientForceIO.ai | AI client management |
| 31 | Telegram Bot Ecosystem | Brian's communication stack |

### Finance & Trading (6 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 33 | CryptoStreemz | Crypto trading platform, signals, analytics |
| 34 | Crypto Trading Education | Learn crypto trading |
| 35 | Trading Bot | Automated crypto & forex trading |
| 36 | Options Trading Scout | Find best options deals |
| 37 | Tax Liens | Tax lien investing guide |
| 38 | Real Estate | Intel, leads, investing opportunities |

### Health & Wellness (8 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 39 | Wellness Technology | Health gadgets, tracking, innovation |
| 40 | Fitness Training | Science-based workouts |
| 41 | Home Gym Equipment | Build your home gym |
| 42 | Functional Medicine | Root cause health |
| 43 | Gut Health | Microbiome & digestive wellness |
| 44 | Mental Health | Wellness & emotional balance |
| 45 | Sleep Optimization | Better sleep science |
| 46 | Nutrition Supplements | Evidence-based guide |
| 47 | Blood Sugar Scout | Glucose monitoring & health |
| 48 | Preventive Health | Stay ahead of disease |
| 49 | Recovery Tools | Optimize your recovery |
| 50 | Stress Management | Find your calm |
| 51 | Weight Loss Programs | Science-based approaches |

### Infrastructure & Integration (6 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 52 | PostgreSQL | Database for AI workflows |
| 53 | Python | AI automation scripting |
| 54 | Webhook & API Integration | Complete guide |
| 55 | Ecosystem Integration | Connecting all Brian's tools |
| 56 | Server Building | Brian's server & rack expertise |
| 57 | AI Hardware Ecosystem | Builds, mining & infrastructure combined |

### Communication & Messaging (2 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 58 | WhatsApp & Future Messaging | Brian's vision for internet messaging |
| 59 | Telegram Bot Ecosystem | Brian's communication stack |

### Business & Marketing Tools (10 clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 60 | Business Stack | ContactFlowCRM & marketing tools |
| 61 | Systeme.io | Complete all-in-one guide |
| 62 | Affiliate Business Stack | Brian's complete affiliate stack |
| 63 | Dead MLM | Avoid MLM scams & find legitimate opportunities |
| 64 | MunchEye | Affiliate launch calendar & insights |
| 65 | MyLeadGenSecret | Lead generation secrets |
| 66 | Revenue VP | Revenue optimization & management |
| 67 | Vera Enrichment | People & business intelligence |
| 68 | Social Media Scout | Content & audience insights |
| 69 | Webinar Scout | Online events & lead generation |

### Niche & Additional (10+ clusters)

| # | Cluster | Focus |
|---|---------|-------|
| 70 | Deal Flipping | Find & flip deals for profit |
| 71 | Deal Desk Insider | Premium deal access |
| 72 | All In Club | Membership strategy & growth |
| 73 | Driving Dollars Digest | Complete personal finance guide |
| 74 | Oliabo Complete Product Line | Every product explained |
| 75 | Neumi Complete Guide | Complete glutathione wellness guide |
| 76 | Le-Vel Complete Ecosystem | MyFresh meals & products |
| 77 | Got Backup Deep Dive | Data protection deep dive |
| 78 | Got Backup Onboarding | Get started with data protection |
| 79 | Got Backup Knowledge Management | Knowledge management & data organization |
| 80 | Neumi Nutriswish Deep Dive | Glutathione supplement deep dive |
| 81 | Oliabo EVOO Autoship | Recurring revenue strategy |
| 82 | Neumi Nutriswish Autoship | Recurring revenue strategy |
| 83 | All-In Club Membership | Membership strategy & growth |
| 84 | Google Pixel & Wearables | Brian's picks |
| 85 | Fix & Flip Hardware | Brian's guide to finding deals |
| 86 | Server Building Guide | Brian's server & rack expertise |
| 87 | Brian's 5 Deaths Journey | Personal recovery story |
| 88 | Future of Internet Messaging | Beyond WhatsApp |
| 89 | CryptoStreemz Platform Deep Dive | Crypto trading platform deep dive |
| 90 | CryptoStreemz Analytics | Deep market analysis |
| 91 | ContactFlowCRM Enterprise | Scale your CRM |
| 92 | ContactFlowCRM Training | Master your CRM |
| 93 | Business Stack Tools | Complete toolkit review |
| 94 | Driving Dollars Digest Advanced Forex | Advanced forex strategies |
| 95 | Driving Dollars Digest Advanced Options | Advanced options strategies |
| 96 | Driving Dollars Digest Community | Financial network |
| 97 | Driving Dollars Digest Crypto | Crypto & digital assets |
| 98 | Driving Dollars Digest Real Estate | Real estate investing |
| 99 | CampassOrbit Housing | Apartments near campus |
| 100 | CampassOrbit Jobs | Employment near universities |

**Total: 100 unique blogs** across 100+ consolidated clusters, each with unique SEO phrase pools targeting 150K monthly visitors.

The `blog_manager.py` tool at `/home/successbrian/.local/bin/blog_manager.py` manages all blog clusters and ideas via the `ecosystem_central` PostgreSQL database.

```bash
# List all blog clusters
blog_manager.py clusters

# List all ideas with scores
blog_manager.py list

# Score and rank all ideas using 100-point matrix
blog_manager.py score

# Show detailed scoring breakdown for an idea
blog_manager.py scoring <id>

# Show dashboard with cluster breakdown
blog_manager.py dashboard

# Show publish queue (approved ideas, ordered by phase)
blog_manager.py queue

# Show next N blogs to publish
blog_manager.py next 5

# Show top N ideas by score
blog_manager.py top 10

# Show status summary
blog_manager.py status

# Show cluster/category breakdown
blog_manager.py categories

# Validate an idea with the scoring formula
blog_manager.py validate <id>

# Mark idea as Gemini validated
blog_manager.py gemini-validate <id>

# Record performance metrics
blog_manager.py perf <id> <traffic>

# Show cluster info for an idea
blog_manager.py cluster <id>

# Add a new blog cluster
blog_manager.py add "Title" --cluster 1 --svi 35 --sdv 30 --aeoi 20 --map 15

# Migrate data from seo_blogs schema
blog_manager.py migrate
```

### Database Direct Access

For bulk operations, use `psql` directly:

```bash
# Count clusters
sudo -u postgres psql -d ecosystem_central -c "SELECT COUNT(*) FROM blog_manager.topic_clusters;"

# List all clusters with visitor targets
sudo -u postgres psql -d ecosystem_central -t -A -F "|" \
  -c "SELECT cluster_name, cluster_keyword, description FROM blog_manager.topic_clusters ORDER BY cluster_name;"

# Find duplicates by keyword overlap
sudo -u postgres psql -d ecosystem_central -t -A -F "|" \
  -c "SELECT cluster_name, cluster_keyword FROM blog_manager.topic_clusters WHERE cluster_keyword LIKE '%pattern%';"

# Move ideas between clusters (dedup consolidation)
sudo -u postgres psql -d ecosystem_central -c "UPDATE blog_manager.ideas SET cluster_id = <primary_id> WHERE cluster_id = <duplicate_id>;"

# Delete a cluster (after moving its ideas)
sudo -u postgres psql -d ecosystem_central -c "DELETE FROM blog_manager.topic_clusters WHERE cluster_keyword = '<keyword>';"
```

### Consolidation Workflow

When duplicates are found, follow this exact procedure:

1. **Identify the primary cluster** — keep the one with the highest visitor target or most comprehensive description
2. **Merge ideas** — `UPDATE blog_manager.ideas SET cluster_id = <primary_id> WHERE cluster_id = <duplicate_id>`
3. **Delete the duplicate** — `DELETE FROM blog_manager.topic_clusters WHERE cluster_keyword = '<duplicate_keyword>'` (must be done after moving ideas due to foreign key constraint)
4. **Regenerate replacements** — for each duplicate removed, generate a genuinely unique blog cluster covering a different ecosystem area or topic angle
5. **Verify count** — `SELECT COUNT(*) FROM blog_manager.topic_clusters` should return 100 after all consolidations

**Critical Rule:** Never delete a cluster before moving its ideas. The `ideas.cluster_id` foreign key constraint will block deletion and silently fail (0 rows deleted), leaving orphaned ideas.

**Critical Rule:** Before adding a new blog cluster, check if an existing cluster already covers the same topic, affiliate program, or ecosystem area. If yes, consolidate or skip. Only add genuinely unique clusters that improve the ecosystem.

## 6-Month Execution Blueprint

### Phase 1: Indexing & Rapid Authority Blitz (Months 1–2)
- Publish Priority 1 topics first (40 posts)
- Submit sitemaps to Google Search Console immediately
- Ping IndexNow APIs for 24-hour crawling enforcement
- Every post: Markdown benchmark table in top 20%, exact code snippets, AEO headers

### Phase 2: Interlinking & Topic Clustering (Months 3–4)
- Publish Priority 2 topics (40 posts)
- Internal link architecture: every diagnostic post links to its cluster Pillar Post
- Insert affiliate links (Amazon/Newegg for hardware, Hostinger for infrastructure)
- Begin repurposing: 1 blog → 1 Medium + 1 X thread + 1 Instagram carousel + 1 AEO blog

### Phase 3: AEO Optimization & Expansion (Months 5–6)
- Publish Priority 3 topics (20 posts)
- Run Perplexity/SearchGPT queries for target keywords — adjust headers to mirror AI engine questions
- Review Google Search Console for positions 4–10 — add FAQ sections to jump to top 3
- Update existing posts with new AEO snippets based on AI engine citation gaps

## AEO Optimization Checklist (per post)

- [ ] Post title mirrors exact AI engine query phrasing
- [ ] First H2 contains the target question verbatim
- [ ] Structured Markdown table in first 30% of content
- [ ] Step-by-step code/setup sequence included
- [ ] No subjective opinion blocks (AI engines prefer structured answers)
- [ ] FAQ section at bottom with 3–5 target questions
- [ ] Internal links to 2+ related cluster posts
- [ ] Affiliate links in hardware spec tables
- [ ] Submitted to IndexNow within 24 hours of publish

## Hosting

- Provider: Hostinger Cloud Starter ($20/mo)
- Capacity: 100 blogs on single account (subdirectories)
- December migration: Export all blogs → self-hosted WordPress server

## MLM Blog Architecture

The blog ecosystem includes a dedicated set of MLM/Network Marketing blogs alongside the tech/hardware blogs. These are separate from the AI infrastructure blog and serve the Oliabo community and affiliate ecosystem.

### Blog Categories

| Category | Blogs | Purpose |
|----------|-------|---------|
| **MLM/Network Marketing** | Oliabo community site, Got Backup (w/ Surf Shark affiliate), Le-Vel myfresh meals, Le-Vel products, Neumi (glutathione health), AegeanVedaFlow, Millionaire Man Cave, General Network Marketing | Community building, distributor recruitment, product promotion |
| **Tech/Hardware** | DealsDesk hardware + AI infrastructure, AI workflows (n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL) | Hardware deals, AI infrastructure guides, tool reviews |
| **Crypto** | Harbor Hashrate | Crypto mining/hosting content |
| **Tools/Software** | Systeme.io, Business Stack | Marketing tool reviews, funnel building |

### Blog Ownership & Management

| Blog | Owner/Managed By | Content Focus |
|------|-----------------|---------------|
| Oliabo community site | Oliabo Lead | 10 Oliabo-specific content topics, community engagement |
| Got Backup | Got Backup VP | Backup solutions, Surf Shark affiliate |
| Le-Vel myfresh meals | Le-Vel VP | Health/nutrition content |
| Le-Vel products | Le-Vel VP | Product reviews, usage guides |
| Neumi | Neumi VP | Glutathione health content (NOT crypto) |
| DealsDesk hardware | DealsDesk (Altair) | DDR3 inference, chip/platform selection, EPYC 7002, GPU builds |
| AI workflows | DealsDesk (Altair) | n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents |
| Harbor Hashrate | Harbor Hashrate VP | Crypto mining/hosting |
| Systeme.io | Systeme.io VP | Marketing tool reviews |
| Business Stack | Business Stack VP | Business tools and workflows |

### Key Distinctions

- **DealsDesk is NOT a blog topic** — it oversees hardware builds + AI infrastructure blog content but is not itself a blog
- **Mavity is a Hermes Agent** — watchdog/orchestration, NOT a blog topic. It does not appear in the blog portfolio.
- **Core 4 Solutions is NOT a blog topic**
- **Surf Shark is an affiliate program, not a blog** — it's promoted within the Got Backup blog
- **Neumi = glutathione health MLM, NOT crypto trading**
- **AnythingLLM** (not "EverythingLLM") — AI knowledge base tool
- **n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL** = AI workflows blog

---

## Financial Goals

| Goal | Target | Status |
|------|--------|--------|
| Oliabo monthly commissions | **$100,000/month** | Active — primary revenue target |
| Additional blog affiliate income | On top of Oliabo commissions | Active — secondary revenue stream |
| Social media monetization | Additional income from social channels carrying Oliabo content | Active — pending workflow definition |
| Monthly visitor target | **150,000/month** | Active — upgraded from 50K |

### Monetization Agent Pattern

The monetization agent uses the `blog_manager` database schema for tracking all affiliate programs, outreach, relationships, and usage. This is the single source of truth for monetization data across all blogs.

**Tables:**
- `affiliate_programs` — Registered affiliate programs (Oliabo, Got Backup, Surf Shark, Le-Vel, Neumi, Systeme.io, etc.)
- `affiliate_outreach` — Outreach campaigns and contact tracking
- `affiliate_relationships` — Relationships between blogs and affiliate programs
- `affiliate_usage` — How affiliate links are used across blog content
- `monetization_guidelines` — Rules and policies for monetization content

**Views:**
- `monetization_dashboard` — Aggregate view of all monetization metrics
- `blog_monetization` — Per-blog monetization breakdown

**Idea tracking:** Each blog idea in `blog_manager.ideas` has `affiliate_programs`, `monetization_status`, and `revenue_target` ($5000 default) columns.

---

## Oliabo Content Topics (10 Topics)

The Oliabo community blog has 10 corrected content topics. `recruit_drive` was removed as it's a campaign tag, not a content topic.

| # | Topic | Category |
|---|-------|----------|
| 1 | PRIMA product line | Product |
| 2 | Flex product | Product |
| 3 | Viso Luxe product | Product |
| 4 | EVOO product | Product |
| 5 | Business opportunity | Opportunity |
| 6 | Company leaders | Company |
| 7 | Dr Jerry Zoom | Event/Education |
| 8 | Community testimonials | Social Proof |
| 9 | Wellness line | Product |
| 10 | Lidy Edina | Company/Person |

**Note:** The enrichment specialist is ecosystem-wide (not Oliabo-specific). They enrich all contacts regardless of campaign. Oliabo Lead manages the Oliabo community site and submits topic ideas; the enrichment specialist handles social media mapping and contact enrichment for all MLM blogs.

---

## Rules

- No flip narrative — the business is AI infrastructure and hardware expertise, not flipping
- No struggle story — focus on hardware and AI capabilities, not the build journey
- Authoritative, data-driven tone — lead with benchmarks, specs, and verified data
- One blog at a time — source attribution for all pricing
- Hype-free, plain language — Brian is the author, even if AI-generated
- AEO/SEO formatting (structured tables, code snippets, AI-mirrored headers)
- 1:5 repurposing model (blog → Medium → X → Instagram → AEO blog)
- Nothing publishes until Brian approves
- **$100K/month Oliabo commission goal** — the primary revenue target
- **150K monthly visitor goal** — upgraded from 50K
- **Additional affiliate income** — on top of Oliabo commissions
- **Social media monetization** — additional income from social channels carrying Oliabo content
- All topics scored via 100-point matrix before production
- Monetization agent tracks all affiliate programs via blog_manager schema
- **Decision workspaces:** for new revenue-stream evaluation, create a dedicated AnythingLLM workspace under `/home/successbrian/anything-llm/workspaces/<topic>-research/` with `workspace.json`, `documents/reference/`, and `README.md`. Do NOT scatter research `.md` files at the home directory level.
- **Brian-owned platforms stay separate:** ContactFlowCRM, BannerFlowMgr, SocialFlowMgr, Systeme.io, FlexiFunnels, Hiro.fm, ClientForceIO.ai are Brian-owned projects with real audiences. Keep them as distinct platform-deep-dive blogs. Do NOT fold them into a generic "Business Stack" unless Brian explicitly says to merge.
- **50K/mo floor:** at 100+ blogs, any property below 50,000 monthly uniques is overhead unless it has a credible 2-3 month path to 50K, is already profitable, or carries an asset (domain/backlinks/audience) that would be lost by killing it
- **Agents are not blogs:** Mavity, Workerbee 1-4, and similar Hermes/internal agents must never appear in the blog portfolio. If a doc says "system" in the context of Mavity, it means SuccessBrianOS, not Mavity itself
- **Brian-owned platforms stay separate:** ContactFlowCRM, BannerFlowMgr, SocialFlowMgr, Systeme.io, FlexiFunnels, Hiro.fm, ClientForceIO.ai are Brian-owned projects with real audiences. Keep them as distinct platform-deep-dive blogs. Do NOT fold them into generic "Business Stack" unless Brian explicitly says to merge