---
name: content-funnel
description: Brian's content ecosystem — Medium teasers → Substack long-form → niche blogs. All marketing agents funnel article ideas through the Blogging Specialist. One article at a time, dominate it before moving on.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Content Empire Architecture

> **Updated: July 28, 2026 — Gemini Round 16.** Pivoted from one-article-at-a-time content funnel to full-scale content empire with automated video production, self-built tooling, and AEO structured data strategy.

## The Tool Stack (Paul Ponna First, Free Second, Build Own Third)

| Function | Tool | Cost |
|----------|------|------|
| Voice cloning | clonevoices.ai (Paul Ponna) | Owned |
| Talking head video | talkingphotos.ai (Paul Ponna) | Owned |
| Image generation | Gemini (Nano Banana) | Free |
| Video clip generation | Veo (daily quota) | Free |
| Screen capture | OBS | Free |
| API routing | n8n (VPS, self-hosted) | Free |
| Funnels | Systeme.io / FlexiFunnels | Owned |
| CRM | ClientForceAI | Owned |
| Audio/podcast | Hiro.fm | Owned |
| Video assembly | Self-built CapCut engine (FFmpeg) | One-time build |
| Graphics | Self-built Canva engine (HTML→PNG) | One-time build |
| Video clipping | Self-built engine (Whisper+FFmpeg) | One-time build |
| Text overlays | Self-built dynamic text engine | One-time build |

**Rule:** Never pay monthly for something we can build once. Paul Ponna tools where they exist. Free/open-source everywhere else. Build our own when neither works. Only pay if the tool directly prints money.

## Video Factory Pipeline

```
TOPIC (from Strategy Engine)
  ↓
SCRIPT (Brian Clone Engine — voice, knowledge, style)
  ↓
VOICE (clonevoices.ai — Brian narration)
  ↓
VISUALS (talkingphotos.ai + OBS screen capture + Veo B-roll + Gemini graphics)
  ↓
ASSEMBLY (Self-built CapCut engine — FFmpeg JSON timeline)
  ↓
TEXT OVERLAYS (Self-built dynamic text engine — keyword emphasis, quotes, stats)
  ↓
THUMBNAIL (Self-built Canva engine)
  ↓
PUBLISH (YouTube + AEO blog post + social clips)
```

One command. Zero Brian required. The clone engine learns his voice from all existing content and generates scripts indistinguishable from what he'd write.

## AEO Structured Data > Keyword Spam Blogs

The 2018 model of 100 keyword-stuffed WordPress blogs is dead. AI answer engines (Perplexity, Gemini, SearchGPT) replaced Google's ten blue links. They cite sources with structured data, entity citations, and fact-dense comparison tables.

**New approach:** Each blog is a hyper-specific authoritative micro-node with JSON-LD structured data, original benchmarks, comparison tables. Answer engines index these as primary sources.

## Hub-and-Spoke Social Distribution

NOT 50 posts/day on one profile (account-burning). Instead:
- **Hub:** 3-5 high-signal authoritative posts/day on primary brand account
- **Spokes:** 10-15 automated satellite/affiliate niche feeds doing variation testing
- Winners graduate to hub. Losers stay siloed.
- Satellites test hooks, formats, and niches without risking the core brand.

## Content Repurposing Engine — Popularity-Based Model

One piece of content spawns platform-optimized children based on popularity:
```
Published article
  ├→ Short content (if engagement is high)
  ├→ Video content (if engagement is high)
  ├→ Social media promotion (if engagement is high)
  ├→ Long-form video content (if engagement is high)
  └→ More short content, more video, more social (if it keeps growing)
```

The more popular the article becomes, the more content is created from it. Popularity is the trigger — not a fixed schedule or ratio. High-performing content gets more production investment; low-performing content doesn't.

The clipping engine (self-built) handles transcript→clip detection→reformat→caption→publish. The 1:10 ratio was a target; the popularity-based model is the actual approach.

## Asset Library — Build Forward, Not Per Video

Stop creating every video from scratch. Build a reusable modular asset library:
- Intro/outro templates, lower thirds, transitions
- Explainer graphics, architecture diagram templates
- B-roll segments (Veo-generated daily, stored and tagged)
- Hook clips, common explanations of key concepts

Every new video pulls 70% from the library and generates 30% new. The library compounds over time — production gets faster and quality gets higher. Generate Veo clips and Gemini graphics every day, even without immediate use. Build ahead of demand.

## Competitive Moat — Proprietary Data

LLMs can generate infinite generic commentary. They cannot fabricate:
- Real hardware benchmarks from the Xeon fleet
- Automation failure logs with exact error chains
- Cost-per-lead metrics from live Oliabo campaigns
- Pipeline throughput numbers from production systems

Publish this real data. Answer engines cite it as primary sources. Competitors cannot replicate it. This is the uncopyable moat.

## Platform-Specific Content Physics (2026)

| Platform | Ranking Signal | Winning Format | Fatal Mistake |
|----------|---------------|----------------|---------------|
| YouTube | Watch time + retention curve | Deep-dive screen-shares | Slow intros, stock B-roll |
| LinkedIn | First-hour dwell + comments | Contrarian case studies, carousels | External link in body |
| X/Twitter | Bookmarks + reply velocity | Dense technical breakdowns | Hashtag stuffing |
| Shorts/Reels | Loop rate + 3s completion | Visual hook + text-on-screen | Watermarked reposts |
| AI Engines | Citations + structured tables | Fact-dense comparison matrices | Fluffy intros without data |

## 24-Hour Sprint — Prove the Factory

To validate the entire architecture without getting bogged down:
1. **Hours 0-4:** One Systeme.io/FlexiFunnels landing page with a proprietary lead magnet
2. **Hours 4-8:** n8n webhook pipeline on VPS — capture leads → ClientForce + Hiro.fm
3. **Hours 8-16:** One 20-minute YouTube screen-share walkthrough with diagrams and timestamps
4. **Hours 16-24:** Clip 5 Shorts, publish AEO blog post, trigger email/WhatsApp nurture sequence

One sprint proves the entire concept. Then scale.

# Original Content Funnel Architecture (Pre-July 2026)

## The Stack
```
Medium (teaser, algorithm reach)
  └── links to → Substack (long-form, subscriptions)
                    └── feeds → Niche Blogs (SEO, owned domains)
                                    └── points back to Substack + socials
```

## How It Works

### Medium
- Short, punchy teaser articles. 300-500 words.
- Purpose: reach via Medium's algorithm + built-in audience
- Limited slots per week — competitive, agents pitch the Blogging Specialist
- Links point to Substack for the full long-form article

### Substack
- Long-form, high-value articles. 1500-2000 words.
- Purpose: build email subscriber list, deep content, monetization
- Minimum 1 killer article per week per topic
- This is where the real content lives — people subscribe here

### Niche Blogs
- Owned domains targeting specific keywords (e.g. for Got Backup)
- SEO play — capture search traffic
- Point back to Substack and social media channels

## Agent Workflow: Pitching Content

1. Any marketing/scout agent with an article idea → pitches to the **Blogging Specialist**
2. Blogging Specialist vets against: buyer intent, SEO potential, Medium algorithm fit
3. If it earns a Medium slot → written as a teaser linking to Substack
4. Full deep-dive version goes on Substack
5. Niche blog version (if applicable) links to Substack

### Content Generation Pipeline — Multi-Step Quality Loop

The content generation pipeline is a rigorous multi-step loop designed to produce bulletproof articles. This replaces the old "one article at a time" workflow.

#### Step 1 — Research (Multiple Agents)
Multiple research agents write 200-400 word subtopic sections independently. Each agent focuses on a specific angle or data point.

#### Step 2 — Synthesis (Shakespeare Voice)
Shakespeare Voice (trained on Brian's voice and blogging style) ties all subtopic sections into a cohesive article draft. Shakespeare Voice is the single agent responsible for enforcing Brian's voice and style across all content.

#### Step 3 — Skeptic Review (Shakespeare Skeptic)
Shakespeare Skeptic — an agent trained to be deeply skeptical and adversarial — reads the draft and finds every issue, unusual point, problem, or claim that needs verification. It outputs specific questions and disputed points.

#### Step 4 — Verification Loop
Shakespeare Voice assigns research agents to verify each disputed point. Each claim must be supported by 3+ independent websites. Research agents report findings back to Shakespeare Voice.

#### Step 5 — Rewrite
Shakespeare Voice rewrites the article based on verified research, resolving all disputed points.

#### Step 6 — Skeptic Re-read
Shakespeare Skeptic reads again. Loop continues (Steps 4-6) until Shakespeare Skeptic loves the article and cannot find anything major wrong with it.

#### Step 7 — Media Enrichment (Shakespeare Voice)
Shakespeare Voice reads the final article and adds:
- Images (Gemini Nano Banana, blog-specific branding)
- Video clips (Veo)
- Info graphics
- Audio content
- Other compelling media

#### Step 8 — Interlinking
Shakespeare Voice studies related articles on the blog and links them at the bottom with summaries. Deep interlinking between articles on the same blog.

#### Step 9 — Draft Publishing
Article is published to draft status.

#### Step 10 — Brian Review & Publish
Brian reviews the draft and publishes.

#### Step 11 — Popularity-Based Repurposing
After publishing, the article is considered for short content, video content, social media promotion, and long-form video content. The more popular it becomes, the more content is created from it. Popularity is the trigger — not a fixed schedule.

**Pitfall:** Do not skip the skeptic loop. The skeptic is what catches errors, unsupported claims, and weak arguments before Brian sees them. Every loop iteration makes the article stronger.

**Pitfall:** Do not let Shakespeare Voice skip verification. If the skeptic flags a claim, it MUST be verified by research agents with 3+ sources before the article proceeds.

---

### Consolidation Rules (per Brian's feedback — Aug 2026)
- **One site per brand.** AegeanVedaFlow = 1 site (not 2). Systeme.io = 1 site (not 11). Driving Dollars Digest = 1 personal finance blog (not 6).
- **CampassOrbit.com** = 1 new blog site covering college/university communities — apartments near campuses, jobs, community forums, student life, alumni network. NOT AI bot building, eBay/craigslist scraping, or hardware finding.
- **AegeanVedaFlow.com** = single community site focused on GLUTATHIONE: Neumi nutriswish provides it, Oliabo prima makes it stronger. $30/mo all-in club membership.
- **Blood Sugar Scout** — Brian's personal journey including dying 5 times. Powerful personal story angle.
- **Bundle Scout** — REMOVED. Brian confirmed he's not good at bundle scouting yet.
- **No hyped or inflated blog counts.** Each blog is a real, focused site with its own SEO phrase pool.

### Deduplication Audit Workflow
When generating blog clusters, always check for duplicates before inserting into the database. Use `blog_manager.py clusters` to list existing clusters, then compare new ideas against existing ones by keyword overlap, affiliate program overlap, and topic similarity. Remove duplicates and consolidate sub-topics into single sites.

**Pitfall:** Do NOT create multiple blogs for the same brand/site. One site = one blog cluster. Consolidate sub-topics into a single site with multiple SEO phrases covering different angles. Brian explicitly corrected this: AegeanVedaFlow is 1 site, systeme.io is 1 site, Driving Dollars Digest is 1 blog, CampassOrbit is 1 site about college communities (NOT AI/hardware).

**Pitfall:** Do NOT create blogs for topics Brian is not good at or does not care about (e.g., Bundle Scout). Ask Brian before adding a new blog cluster.

**Pitfall:** Do NOT create blogs for generic/unclear topics with no clear ecosystem connection (e.g., Send Coordinator, Meggsn). Every blog must tie to Brian's ecosystem or his personal journey.

### Blog Management CLI
The blog management system (`blog_manager.py`) supports a `clusters` command for listing all blog clusters:
```bash
blogmanager clusters              # List all 100 blog clusters
```

### Unique Ideas Directive
When generating blog ideas, always prioritize unique ideas over duplicated ones. Brian's directive: "Keep coming up with unique ideas not duplicated ideas. Look for ways to improve the entire ecosystem. Every heartbeat."

**Rule:** Before adding a new blog cluster, check if an existing cluster already covers the same topic, affiliate program, or ecosystem area. If yes, consolidate or skip. Only add genuinely unique clusters that improve the ecosystem.

One of the 100 blogs is an Oliabo community site managed by Oliabo Lead. The blogging unit operates as a coordinated system:

| Agent | Role | Scope |
|-------|------|-------|
| **Oliabo Lead** | Manages the Oliabo community site, content topics, content calendar, distributor outreach | Oliabo-specific blogs only |
| **DealsDesk** | Pricing, inventory, hardware data for blog content | All blogs (hardware/AI content) |
| **Altair** | Orchestrates the whole unit, manages scoring system, execution timeline, agent coordination | All blogs |
| **Other agents** | Feed affiliate promotions into the system | Distributed across all blogs as banner ads |

**Enrichment Specialist** is ecosystem-wide (not Oliabo-specific). They enrich Oliabo leads, Got Backup leads, and all technology contacts without respect to which campaign they're in. Enrichment specialist is NOT part of the blogging unit.

**Affiliate Promotion Model:** Each agent can feed "affiliate" type promotions into the system. These get distributed across all blogs as banner ads, with each blog promoting appropriate other sites based on topic relevance — like affiliate offers.

---

### Monetization Agent — Affiliate Tracking via blog_manager

The monetization agent uses the `blog_manager` schema in `ecosystem_central` to track all affiliate relationships:

| Table | Purpose |
|-------|---------|
| `affiliate_programs` | Programs, commission structure, geo restrictions |
| `affiliate_outreach` | Outreach efforts, contacts, responses |
| `affiliate_relationships` | Established relationships with terms |
| `affiliate_usage` | Which blog uses which affiliate, performance |
| `monetization_guidelines` | AnythingLLM documents, vetted status |

The monetization agent actively searches for new affiliate programs (MunchEye, etc.) and matches them to relevant blog topics. All content areas need affiliate income. MunchEye is a key platform for discovering affiliate opportunities.

## Blog Architecture: 100 Unique Blogs

Brian wants **100 unique blogs**, each capable of generating 50,000+ visitors per month within 6 months. Each blog has its own unique SEO phrase pool (20-75 phrases per blog). This is thousands of SEO ideas total, not 100.

**Key distinction:** 100 blogs ≠ 100 SEO topics. Each blog is a standalone site with its own topic pool, SEO strategy, and direct goals (visibility, authority, audience growth). Revenue may occur as a byproduct — but optimizing for revenue produces the wrong content. Quality content → audience → authority → revenue follows naturally.

### Blog Count & Direct Goals

| Metric | Target |
|--------|--------|
| Total blogs | 100 unique blogs |
| Monthly visitors per blog | 50,000+ (floor, not ceiling) |
| Monthly visitor goal (updated) | **150,000** per blog |
| Publication cadence | Consistent daily/weekly output |
| Content authority | Expert-level, Brian's voice, data-driven |
| Ecosystem visibility | Feeds funnel, drives awareness |

**Revenue outcomes (results, NOT blogging KPIs):**
- Revenue occurs through blogging as a byproduct. Revenue may flow through any channel — blogging, DealsDesk, Oliabo, direct sales, affiliate, or any other path. Blogging focuses on content; revenue is the ecosystem's responsibility.

### Blog Management System — Self-Contained

The blog management system is a **self-contained unit** with its own goals, projects, and tasks. It functions independently based on input from the ecosystem.

**SBOS relationship:** SBOS monitors ecosystem-wide financial goals. If an ecosystem area isn't meeting its goals, SBOS can signal to the blog system that more blogs or more traffic is needed. But SBOS does NOT give specific management suggestions. The blog system makes its own management decisions.

**Pitfall:** Do not let SBOS micromanage the blog system. SBOS is a signal source, not a management layer. The blog system owns its goals, content calendar, and publishing decisions.

### Monetization Agent — blog_manager Schema

The monetization agent uses the `blog_manager` schema in `ecosystem_central` to track all affiliate relationships:

| Table | Purpose |
|-------|---------|
| `affiliate_programs` | Registered affiliate programs (Oliabo, Got Backup, Surf Shark, Le-Vel, Neumi, Systeme.io, etc.) |
| `affiliate_outreach` | Outreach campaigns and contact tracking |
| `affiliate_relationships` | Relationships between blogs and affiliate programs |
| `affiliate_usage` | How affiliate links are used across blog content |
| `monetization_guidelines` | Rules and policies for monetization content |

**Views:**
- `monetization_dashboard` — Aggregate view of all monetization metrics
- `blog_monetization` — Per-blog monetization breakdown

**Idea tracking:** Each blog idea in `blog_manager.ideas` has `affiliate_programs`, `monetization_status`, and `revenue_target` ($5000 default) columns.

**MunchEye** is a key platform for discovering affiliate opportunities. All content areas need affiliate income.

### Blog List (100 Blogs — Consolidated & Deduplicated)

**Consolidation Rules (per Brian's feedback — Aug 2026):**
- **One site per brand.** AegeanVedaFlow = 1 site (not 2). Systeme.io = 1 site (not 11). Driving Dollars Digest = 1 personal finance blog (not 6).
- **CampassOrbit.com** = 1 new blog site covering college/university communities — apartments near campuses, jobs, community forums, student life, alumni network. NOT AI bot building, eBay/craigslist scraping, or hardware finding.
- **AegeanVedaFlow.com** = single community site focused on GLUTATHIONE: Neumi nutriswish provides it, Oliabo prima makes it stronger. $30/mo all-in club membership.
- **Blood Sugar Scout** — Brian's personal journey including dying 5 times. Powerful personal story angle.
- **Bundle Scout** — REMOVED. Brian confirmed he's not good at bundle scouting yet.
- **No hyped or inflated blog counts.** Each blog is a real, focused site with its own SEO phrase pool.

**MLM/Wellness Blogs (3):**
1. Oliabo Community - Health & Wellness Network (managed by Oliabo Lead)
2. Oliabo Prima Autoship - The Power of Autopilot
3. Oliabo EVOO - Extra Virgin Olive Oil Wellness

**Got Backup Blog (1):**
4. Got Backup - Data Protection & Backup Solutions (includes onboarding, knowledge management sub-topics)

**Le-Val Blogs (3):**
5. Le-Val MyFresh Meals - Health & Nutrition
6. Le-Val Products - Full Product Line Review
7. Le-Val Wellness - Health & Nutrition Products

**Neumi Blog (1):**
8. Neumi - Glutathione Health & Wellness

**AegeanVedaFlow Blog (1):**
9. AegeanVedaFlow.com - Single community site (glutathione focus, all-in club)

**Millionaire Man Cave Blog (1):**
10. Millionaire Man Cave - Wealth & Lifestyle

**Network Marketing Blog (1):**
11. General Network Marketing - MLM Strategies & Tips

**DealsDesk + AI Infrastructure Blog (1):**
12. DealsDesk Hardware - AI Infrastructure & Builds (combined with Harbor Hashrate)

**AI Workflows Blog (1):**
13. AI Workflows - Automation & Agent Tools (n8n, AnythingLLM, A2A hub, OpenClaw, Hermes, Python, PostgreSQL)

**Crypto/Finance Blog (1):**
14. Driving Dollars Digest - Personal Finance & Investing (stocks, options, covered calls, forex, tax liens, real estate liens)

**Systeme.io Blog (1):**
15. Systeme.io - All-in MLM Platform (CRM, email marketing, funnels, courses, membership, affiliate management)

**CampassOrbit Blog (1):**
16. CampassOrbit.com - College & University Communities (apartments, jobs, forums, student life, alumni network)

**Personal Brand Blog (1):**
17. Personal Brand Building - Authentic Authority Online

**Health & Wellness Blog (1):**
18. Blood Sugar Scout - Glucose Monitoring & Health (Brian's personal journey, died 5 times)

**Fix & Flip / Hardware Blog (2):**
19. Fix & Flip Hardware Guide - Brian's Guide to Finding Deals
20. Server Building Guide - Brian's Server & Rack Expertise

**Messaging Blog (1):**
21. WhatsApp & The Future of Internet Messaging (Brian's vision, not Meggsn)

**Ecosystem Integration Blog (1):**
22. Ecosystem Integration Guide - Connecting All Brian's Tools

**Deep Dive Platform Blogs (10+):**
23. n8n Automation - Complete Guide to Workflow Automation
24. AnythingLLM - Local AI Document Processing
25. OpenClaw - AI Agent Gateway & Management
26. Hermes Agent - AI Agent Framework Deep Dive
27. PostgreSQL - Database for AI Workflows
28. Python - AI Automation Scripting
29. A2A Hub - Multi-Agent Communication Protocol
30. Kilo Code Gateway - AI Model Routing
31. ContactFlowCRM - CRM Platform Deep Dive
32. BannerFlowMgr - Banner & Ad Management Deep Dive
33. SocialFlowMgr - Social Media Management Deep Dive
34. FlexiFunnels - Funnel Builder Deep Dive
35. Hiro.fm - AI Voice & Audio Deep Dive
36. ClientForceIO.ai - AI Client Management Deep Dive
37. Mavity - Agent Watchdog & Orchestration Deep Dive
38. Telegram Bot Ecosystem - Brian's Communication Stack
39. Webhook & API Integration - Complete Guide

**AI Hardware Ecosystem Blog (1):**
40. AI Hardware Ecosystem - Builds, Mining & Infrastructure

**Crypto Trading Blog (1):**
41. CryptoStreemz Platform - Crypto Trading Deep Dive

**Driving Dollars Digest Blog (1):**
42. Driving Dollars Digest - Complete Personal Finance Guide

**Brian's Journey Blogs (2):**
43. Brian Lathe - AI Journey & Hardware Building Story
44. Brian Lathe - Hardware Building Journey & Lessons

**Google Pixel & Wearables Blog (1):**
45. Google Pixel Phones & Wearables - Brian's Picks

**Affiliate Business Stack Blog (1):**
46. Affiliate Business Stack - Brian's Complete Stack

**Wellness Technology Blog (1):**
47. Wellness Technology & Health Innovation

**Fitness & Nutrition Blog (1):**
48. Fitness Training - Science-Based Workouts

**Sleep & Recovery Blog (1):**
49. Sleep Optimization - Better Sleep Science

**Mental Health Blog (1):**
50. Mental Health - Wellness & Emotional Balance

**Nutrition & Supplements Blog (1):**
51. Nutrition Supplements - Evidence-Based Guide

**Real Estate Blogs (3):**
52. Real Estate Intel - Market Intelligence & Property Data
53. Real Estate Lead - Property Leads & Investment
54. Real Estate Scout - Property & Investment Opportunities

**Tax Liens Blog (1):**
55. Tax Liens - Tax Lien Investing Guide

**Trading Blogs (2):**
56. Trading Bot - Automated Crypto & Forex Trading
57. Options Trading Scout - Find the Best Options Deals

**Forex Blog (1):**
58. Driving Dollars Digest - Advanced Forex Strategies

**Social Media Blog (1):**
59. Social Media Scout - Content & Audience Insights

**Webinars Blog (1):**
60. Webinar Scout - Online Events & Lead Generation

**MunchEye Blog (1):**
61. MunchEye - Affiliate Launch Calendar & Insights

**MyLeadGenSecret Blog (1):**
62. MyLeadGenSecret - Lead Generation Secrets

**Revenue VP Blog (1):**
63. Revenue VP - Revenue Optimization & Management

**Vera Enrichment Blog (1):**
64. Vera Enrichment - People & Business Intelligence

**Oliabo Deep Dive Blogs (3):**
65. Oliabo PRIMA - Deep Dive: What Makes It Different
66. Oliabo EVOO - Extra Virgin Olive Oil Deep Dive
67. Oliabo EVOO Autoship - Recurring Revenue Strategy

**Neumi Deep Dive Blog (1):**
68. Neumi Nutriswish - Glutathione Supplement Deep Dive
69. Neumi Nutriswish Autoship - Recurring Revenue Strategy

**Got Backup Deep Dive Blog (1):**
70. Got Backup - Data Protection Deep Dive
71. Got Backup Onboarding - Get Started with Data Protection
72. Got Backup Knowledge Management - Data Organization

**Le-Val Deep Dive Blog (1):**
73. Le-Val MyFresh Meals - Health & Nutrition Deep Dive

**AegeanVedaFlow Deep Dive Blog (1):**
74. AegeanVedaFlow - Holistic Health & Wellness (glutathione focus)

**All-In Club Membership Blog (1):**
75. All In Club - Membership Strategy & Growth

**Personal Finance Deep Dive Blog (1):**
76. Driving Dollars Digest - Complete Personal Finance Guide

**CampassOrbit Deep Dive Blog (1):**
77. CampassOrbit Campus Guide - Everything You Need

**Systeme.io Deep Dive Blog (1):**
78. Systeme.io - The Complete All-in-One Guide

**AI Workflows Deep Dive Blogs (10):**
79. n8n Automation Deep Dive
80. AnythingLLM Deep Dive
81. OpenClaw Agent Deep Dive
82. Hermes Agent Deep Dive
83. PostgreSQL for AI Workflows
84. Python for AI Automation
85. A2A Hub Deep Dive
86. Kilo Code Gateway Deep Dive
87. ContactFlowCRM Deep Dive
88. BannerFlowMgr Deep Dive

**Deep Dive Platform Blogs (cont.) (10):**
89. SocialFlowMgr Deep Dive
90. FlexiFunnels Deep Dive
91. Hiro.fm Deep Dive
92. ClientForceIO.ai Deep Dive
93. Mavity Deep Dive
94. Telegram Bot Ecosystem
95. Webhook & API Integration Guide

**Hardware/Build Blogs (2):**
96. Fix & Flip Hardware Guide
97. Server Building Guide

**Brian's Journey Blogs (2):**
98. Brian Lathe - AI Journey & Hardware Building Story
99. Brian Lathe - Hardware Building Journey & Lessons

**Other Blogs (1):**
100. Ecosystem Integration Guide - Connecting All Brian's Tools
- Meggsn = REFRAMED. Brian uses WhatsApp primarily; this blog is about the future of internet messaging, not just "Meggsn" platform.

**Pitfall:** Do NOT create multiple blogs for the same brand/site. One site = one blog cluster. Consolidate sub-topics into a single site with multiple SEO phrases covering different angles. Brian explicitly corrected this: AegeanVedaFlow is 1 site, systeme.io is 1 site, Driving Dollars Digest is 1 blog, CampassOrbit is 1 site about college communities (NOT AI/hardware).

### What IS and ISN'T a Blog Topic

**IS a blog topic (has its own blog or contributes to a blog):**
- DealsDesk — hardware deals, pricing, inventory (oversees hardware builds + AI infrastructure blog)
- Oliabo — lead management, campaign ops, MLM community
- Got Backup — backup solutions, ecosystem growth
- Le-Vel myfresh meals — health/nutrition (USA only)
- Le-Vel products — all Le-vel products
- Neumi — glutathione health (hydrostat form, bioavailable), MLM company like Oliabo
- Harbor Hashrate — crypto mining (content from AnythingLLM MD files)
- Network marketing — general MLM/affiliate blogs
- AI infrastructure + hardware builds — combined topic (DDR3 inference, EPYC, GPU configs, model sizing)
- AI workflows — n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL
- Personal finance — stocks, options, covered calls, forex, real estate liens (Driving Dollars Digest)

**IS NOT a blog topic:**
- Surf Shark — affiliate program only, promoted on Got Backup or similar blogs
- Mavity — it's an agent, not a blog topic
- Core 4 Solutions — not a blog topic
- AnythingLLM (not "EverythingLLM") — AI knowledge base tool, discussed in AI Workflows blog

**Affiliate programs** (promoted on blogs, not blog topics): Surf Shark, Got Backup, Systeme.io, Le-Vel myfresh meals, and others discovered by the monetization agent.

### Oliabo Community Site — 10 Content Topics

The Oliabo community blog has 10 corrected content topics. `recruit_drive` was removed as it's a campaign tag (`recruit_drive_tag` field), not a content topic.

| # | Topic | Category | Priority |
|---|-------|----------|----------|
| 1 | PRIMA product | product | 1 |
| 2 | Business opportunity | opportunity | 1 |
| 3 | Company leaders | leadership | 1 |
| 4 | Dr Jerry Zoom | event | 1 |
| 5 | Community testimonials | community | 2 |
| 6 | EVOO product | product | 2 |
| 7 | Flex product | product | 2 |
| 8 | Lidy Edina | event | 2 |
| 9 | Wellness line | product | 2 |
| 10 | Viso Luxe product | product | 3 |

Products are: PRIMA, Flex, Viso Luxe, EVOO.

### Content Generation Pipeline — Multi-Step Quality Loop

The content generation pipeline is a rigorous multi-step loop designed to produce bulletproof articles.

#### Step 1 — Research (Multiple Agents)
Multiple research agents write 200-400 word subtopic sections independently. Each agent focuses on a specific angle or data point.

#### Step 2 — Synthesis (Shakespeare Voice)
Shakespeare Voice (trained on Brian's voice and blogging style) ties all subtopic sections into a cohesive article draft. Shakespeare Voice is the single agent responsible for enforcing Brian's voice and style across all content.

#### Step 3 — Skeptic Review (Shakespeare Skeptic)
Shakespeare Skeptic — an agent trained to be deeply skeptical and adversarial — reads the draft and finds every issue, unusual point, problem, or claim that needs verification. It outputs specific questions and disputed points.

#### Step 4 — Verification Loop
Shakespeare Voice assigns research agents to verify each disputed point. Each claim must be supported by 3+ independent websites. Research agents report findings back to Shakespeare Voice.

#### Step 5 — Rewrite
Shakespeare Voice rewrites the article based on verified research, resolving all disputed points.

#### Step 6 — Skeptic Re-read
Shakespeare Skeptic reads again. Loop continues (Steps 4-6) until Shakespeare Skeptic loves the article and cannot find anything major wrong with it.

#### Step 7 — Media Enrichment (Shakespeare Voice)
Shakespeare Voice reads the final article and adds:
- Images (Gemini Nano Banana, blog-specific branding)
- Video clips (Veo)
- Info graphics
- Audio content
- Other compelling media

#### Step 8 — Interlinking
Shakespeare Voice studies related articles on the blog and links them at the bottom with summaries. Deep interlinking between articles on the same blog.

#### Step 9 — Draft Publishing
Article is published to draft status.

#### Step 10 — Brian Review & Publish
Brian reviews the draft and publishes.

#### Step 11 — Popularity-Based Repurposing
After publishing, the article is considered for short content, video content, social media promotion, and long-form video content. The more popular it becomes, the more content is created from it. Popularity is the trigger — not a fixed schedule.

**Pitfall:** Do not skip the skeptic loop. The skeptic is what catches errors, unsupported claims, and weak arguments before Brian sees them. Every loop iteration makes the article stronger.

**Pitfall:** Do not let Shakespeare Voice skip verification. If the skeptic flags a claim, it MUST be verified by research agents with 3+ sources before the article proceeds.

**For big launches (like a new blog): use iterative re-hash.**
Schedule multiple passes that build on each other using cron context_from chains:
- 7am: Initial brainstorm (broad, 20 angles)
- 9am: Re-hash (challenge, tighten, rank)
- 10am: Re-hash (sharpen, narrow to top 10)
- 11am: Re-hash (pick winner)
- 1pm: Re-hash (flesh out winner)
- 4pm: Re-hash (second-guess, check competitors)
- 7pm: Re-hash (write teaser + long-form outline)
- 10pm: Re-hash (final polish)
- 2am: FINAL COMPILE

Each pass reads the previous one's output. Each pass challenges and improves. Brian only sees the final output.

## Product-First Rule for Got Backup Content

When writing about Got Backup, lead with the PRODUCT, not the business opportunity:
- "Here's better backup for less money"
- The 75% payout MLM commission is secondary — only mention if they ask or show interest
- The product sells itself at $9.97/mo with zero-knowledge encryption

## Content Intelligence Loop (Listen → Create → Distribute)

A complementary content sourcing method that feeds the funnel. Not a replacement — the pitch-internal-vet workflow above still applies.

### Step 1 — Listen
- Monitor social platforms for real questions people are asking that Brian could answer:
  - Twitter/X, Reddit, Facebook Groups, LinkedIn, Quora, YouTube comments
- Search domains: backup/security questions, cloud storage complaints, social media growth struggles, event photo frustrations
- Capture: exact phrasing (SEO gold), emotion, engagement level (upvotes, comments, shares)
- Log every signal as a potential content angle

### Step 2 — Create
- For each signal, produce: blog post + short video + social tease
- Title using their exact words (they're already searching for it)
- Write teaser for Medium → full long-form on Substack → SEO version on niche blog
- Link product as the solution, not the other way around

### Step 3 — Distribute
- After publishing, push to engaged audience (downline + warm prospects)
- Personalize: "Someone asked [their exact question] — I just wrote the answer. Thought of you."
- Track opens, clicks, shares
- Report: what resonated, what didn't, what to create next

### Example
1. Reddit user: "My hard drive died and I lost 5 years of family photos" (47 upvotes)
2. → Blog post: "How to Never Lose Your Photos Again"
3. → Push to: everyone in downline + past backup inquiries
4. → Report: 340 views, 28 shares, 4 asked "how do I get this?"

## Two-Funnel Model: Content as the Inbound Pipeline

Content isn't just marketing — it's the **inbound funnel** that feeds warm prospects directly into the Systeme.io followup pipeline.

### Outbound vs Inbound (Clarified June 15, 2026)

| Path | Entry | Touch | Handoff |
|------|-------|-------|---------|
| **Outbound (scout)** | Scout finds suspect | One cold invite email | Event attendance → Systeme.io |
| **Inbound (content)** | Prospect finds Brian's blog/video | Direct interest signal | Systeme.io followup sequence |

### Key Distinction
- A **suspect** is discovered cold — they get one invite email from the scout.
- A **prospect** has shown interest (attended an event OR engaged with content) — they go straight into the followup sequence via Systeme.io or Hiro.fm.
- Content qualifies prospects for you. No cold outreach needed for inbound leads.
- Once someone is in Systeme.io/Hiro.fm, they are **owned by followup/closer**, not the scout or the content creator.

### Systeme.io Integration Path
When a prospect engages with content (fills a form, clicks a CTA, subscribes):
1. `POST /api/v2/contacts` to Systeme.io with email, name, tags (source=blog/video, topic, date)
2. `POST /api/v2/automation/{automationId}/contacts` to drop them into the followup sequence
3. Tags: `source:blog`, `source:youtube`, `topic:[article-topic]`, etc.
4. Webhooks from Systeme.io can report back: converted, purchased, completed sequence

### Affiliate Monetization — Promoting MunchEye/WarriorPlus Launches

Content also feeds the **affiliate monetization pipeline**. Launches discovered via MunchEye that pass vendor vetting become content topics.

### Agent OS Playbook — 13-Module Revenue Ladder

Brian's personal journey transformed into a monetizable course with 5 revenue streams.

**5-Frame Narrative Spine (Brian's Personal Story):**
- Frame 1 (Wonder): First Bolt.new prompt — app emerged from nothing
- Frame 2 (Anger): Cloud cost spreadsheet — subscription tax bleeding profit
- Frame 3 (Commitment): K11-Alpha unboxing — RGB fan surprise on AI workhorse
- Frame 4 (Breakthrough): 3am terminal — first agent triggered successfully
- Frame 5 (Freedom): Silent desk — Meghan running without him typing

**Revenue Architecture (5 streams from one product):**
1. Systeme.io affiliate — woven throughout as THE tool, never a sales pitch
2. Other affiliate products — Paul Ponna, GMKtec, Got Backup, Hostinger
3. Oliabo lead generation — 4-5 contextual bridges into MLM funnel
4. Future Playbook direct sales
5. Monthly coaching → $47-97/mo group → $1,000-2,000/mo 1-on-1

**Every module does four things:** teaches AI skill → demonstrates with Systeme.io → recommends affiliate tool → Oliabo teaser bridge where context fits.

**Systeme.io CRITICAL:** Affiliate tracking is ONLY for Brian's own products. NEVER for MunchEye launches — those use vendor platforms (ClickBank, JVZoo).

**Brian's Authentic Thread:** Hospital bed → "my income depended on my body showing up" → built systems that don't need him. Navy vet → systems discipline. This story is the Playbook's competitive advantage.

See `references/agent-os-playbook.md` for full module structure, revenue ladder, and speaking ladder integration.

### Workflow
1. `affiliate-launch-intelligence` skill discovers and vets launches daily at 6am
2. Approved products get: blog review → social teasers → video script
3. Each piece of content carries Brian's affiliate link + exclusive bonus offer
4. Bonuses differentiate Brian's link from every other affiliate's

### Timing per promoted launch
- T-7 days: Teaser ("Review coming for [Product]")
- T-3 days: Preview content
- Launch day: Full review + bonus offer
- T+3 days: Results / follow-up
- T+7 days: Deep-dive case study

### Bonus Package Strategy
Every promoted product gets a unique bonus bundle (training, templates, case study, session). Bonuses are delivered via a landing page after purchase confirmation. See `affiliate-launch-intelligence` skill for full bonus strategy.

## Content Ideas Pipeline — Every Agent Feeds It

Table: `altair.content_ideas`. Every agent submits content ideas at 5am handoff. Not just the content team — DealsDesk, Oliabo, MunchEye, Altair, every lead agent is a content scout.

**Pipeline flow:**
1. Any agent spots a trend, deal, launch, or angle → INSERT into content_ideas
2. SEO Specialist scores keyword potential
3. Blog Lead reviews + prioritizes + assigns to platform specialists
4. **NEW: Monetization Lead assigns revenue path** (affiliate, MLM funnel, coaching upsell, product review)
5. **NEW: Content gets produced → published → tracked via Analytics Specialist**

**Home-hosted WordPress:** 100 blogs on Hostinger Cloud Starter (Aug-Dec 2026). December migration to own WordPress server on Proxmox LXC containers. The 100-blog Hostinger network is the staging ground — once December migration completes, blogs move to Brian's own hardware (DDR3/DDR4 infrastructure). Zero marginal cost per blog on Hostinger during the staging period.
- **All have 0 training examples** — they need seed content from Brian to learn his voice
Blogging Specialist: now a live Hermes agent (profile: blog-specialist) with 4 night shifts (2am-5am) + 8am dream cycle. SEO Specialist (profile: seo-specialist) feeds winning keywords. Blog Specialist writes content. Both coordinate via knowledge_bridge. Old Gamma agent (100.93.63.98) is deprecated.

Blog content is hosted on Hostinger Cloud Starter during Aug-Dec 2026, then migrates to self-hosted WordPress on Brian's own Proxmox infrastructure in December. The 100-blog network starts on Hostinger and moves to Brian's DDR3/DDR4 hardware after migration.

See `references/agent-os-playbook.md` for the full Agent OS Playbook product architecture — 13 modules, 5 revenue tiers.
- Until seed data exists, content creation is manual

### Blog Specialist Agent (Migration in Progress)

The Blog Specialist is being migrated from Gamma (offline) to Alpha as a full Hermes agent. Implementation status and build queue in `references/blog-specialist-agent.md`. Follows the standard `agent-architecture` pattern: night shift crons, 8am dream cycle, status check-in, PostgreSQL logging.

### SEO Blog Database (New — Aug 2026)

100 blogs managed via `seo_blogs` schema on `ecosystem_central`, hosted on Hostinger Cloud Starter, migrating to own WordPress server in December. The database provides automated ranking, publish queue, and category tracking.

**Schema:** `seo_blogs.ideas` (120 seeded), `seo_blogs.ranked_views` (auto-ranked by SEO score), `seo_blogs.publish_queue` (staggered every 3 days), `seo_blogs.top_100` (quick access view).

**Top 5 by SEO Score:**
1. DDR3 vs DDR4 for LLM Inference (1190, 3400/mo)
2. Building an In-House Outreach Team (1098, 1200/mo)
3. Where to Buy AI Hardware: Best Deals (1089, 3300/mo)
4. Email Deliverability for Outreach Campaigns (1064, 2800/mo)
5. Social Selling vs Cold Email (1056, 3200/mo)

**Distribution:** 50 Oliabo + 50 DealsDesk. Full hosting plan at `references/blog-hosting-plan.md` (dealsdesk-build-system skill).

**Rules:** No hype. Straight facts and truth. Personal struggle is welcome — Brian has a lot to share. Easy for everyone to read and follow, even when covering intense topics. Authoritative, data-driven tone. One blog at a time, multiple relevant topics per blog. Source attribution for pricing. AEO/SEO formatting. Popularity-based repurposing — the more popular a piece, the more content created from it. Nothing publishes until Brian approves. 50K+ views is a floor, not a ceiling — grow blogs beyond 50K if they can. Each blog targets $5K/month affiliate revenue.

### What IS and ISN'T a Blog Topic

**IS a blog topic (has its own blog or contributes to a blog):**
- DealsDesk — hardware deals, pricing, inventory
- Oliabo — lead management, campaign ops, MLM community
- Got Backup — backup solutions, ecosystem growth
- Le-Vel myfresh meals — health/nutrition (USA only)
- Neumi — glutathione health (hydrostat form, bioavailable), MLM
- Harbor Hashrate — crypto mining (content from AnythingLLM MD files)
- Network marketing — general MLM/affiliate blogs
- AI infrastructure + hardware builds — combined topic (DDR3 inference, EPYC, GPU configs, model sizing)
- AI workflows — n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL

**IS NOT a blog topic:**
- Surf Shark — affiliate program only, not a blog topic
- Mavity — it's an agent, not a blog topic
- Core 4 Solutions — not a blog topic
- EverythingLLM → AnythingLLM (correct spelling)

**Affiliate programs** (promoted on blogs, not blog topics): Surf Shark, Got Backup, systeme.io, Le-Vel myfresh meals, and others discovered by the monetization agent.

See `references/blog-hosting-plan.md` for the full hosting plan and calendar.

### Blog Lead Agent (formerly Blog Specialist)

The **Blog Lead** (`blog-specialist` profile) manages sub-agents for each platform, following the same lead+sub-agent pattern as Oliabo Lead.

**Sub-agents (under Blog Lead):**
- Medium Specialist — 400-word teaser articles with SEO headlines, link to Substack
- Substack Specialist — long-form authoritative content, newsletter format
- HashrateHarbor Specialist — crypto+earn-online content, global leader recruitment
- Additional specialists per major blog platform as the 1,500-blog network grows

**Blog Lead responsibilities:**
- Coordinates sub-agents at 2am and 5am shifts
- Reviews `altair.content_ideas` (fed by ALL agents) with SEO Specialist
- Scores, prioritizes, and assigns content to platform specialists
- SEO ↔ Blog feedback loop: SEO finds keywords → Blog writes → Blog rates → SEO adjusts scoring:
- **Profile:** `~/.hermes/profiles/blog-specialist/` with SOUL.md
- **Night shift:** 2am research → 3am brainstorm+vet → 4am draft → 5am handoff
- **8am dream:** Introspection + coordination with MunchEye for affiliate content
- **Status check-in:** `status_blog_specialist.py` → `altair.agent_daily_status`
- **Coordination:** Reads MunchEye's promotion briefs via shift_briefing.py. MunchEye affiliate tracking is on vendor platforms (ClickBank, JVZoo), NOT Systeme.io. Systeme.io is for Brian's own products + email sequences + landing pages.
- **Output target:** 28 pieces/week (14 Substack + 14 Medium)
- **Rule:** One article at a time. Brian never sees the rejects. Present ONE winner.
- **Self-assessment:** 5am handoff includes "Did I hit my content goals? If not, why?"

## Verification Protocol (Altair proposes, Specialists verify)

**Pitfall:** Don't kill underperforming content angles. Investigate and iterate.
- Altair generates ideas (excited, creative, unfiltered). Specialists verify them.
- Blog Specialist verifies content angles against real audience data.
- MunchEye verifies launch quality (vendor reputation, commission, niche fit).
- Low conversion → adjust angle, not abandon. Wrong data → find right data.
- Systeme.io affiliate tracking is ONLY for Brian's own products, NOT MunchEye launches.

## Affiliate Content Loop

Launches from `affiliate-launch-intelligence` that pass vendor vetting feed the content funnel. When Brian approves a tool for promotion:

1. **Blog post** — "Why I Use [Tool] as a Network Marketer" — genuine review from real usage
2. **Short video** (60-90s) — Demo showing the tool in Brian's actual workflow
3. **Social posts** (3-5) — Teasers across platforms, each with affiliate link
4. **Email** — To warm list via Systeme.io: "Found a tool network marketers need"

Key: **Brian should actually use the tool.** If he wouldn't use it, no content gets created. Affiliate content is back-end — for his engaged customer base, not for cold traffic.

## Brian's Personal Story — The Playbook Narrative Spine

Brian's journey is the Playbook's competitive advantage. No other AI course has this.

### 5-Frame Movie Montage
- Frame 1 (Wonder): First Bolt.new prompt. App emerged from nothing.
- Frame 2 (Anger): Cloud cost spreadsheet. Subscription tax bleeding profit.
- Frame 3 (Commitment): K11-Alpha unboxing. RGB fan on AI workhorse.
- Frame 4 (Breakthrough): 3am terminal. First agent trigger worked. "It worked."
- Frame 5 (Freedom): Silent desk. Meghan + agents running without him.

### Key Personal Drivers (from Gemini deep research)
- Hospital experience → "my income depended on my body showing up" → built systems that don't need him
- Navy Nuclear Power → systems-first discipline, operational rigor
- Deepest fear: DEPENDENCY. Not failure — powerlessness. Running FROM being trapped.
- Core values: Sovereignty, Sustainability, Freedom from corporate structures
- What makes him angry: Fake gurus, platform dependency, inefficient software
- Family is the "why" — legacy of autonomy for his kids

### MLM Interview Framework (34 years, 1992-present)
Table: `altair.mlm_interview` — 16 questions across 4 decades. One per session.
Goal: capture real MLM wins, lessons, and the transition from manual to automated.
Key finding: Brian's MLM success is operational mastery, not celebrity. He survived the trenches long enough to realize the industry needed a technical overhaul.

### Clone Voice Audio Strategy
Brian's clonevoices.ai voice narrates the Playbook. Not just his voice — his DELIVERY.
- Wonder: slower pace, higher pitch, curious tone
- Anger: faster pace, lower pitch, forceful
- RGB fan moment: sudden pause → surprised laugh
- Module content: instructional tone, steady pace, confident
- Transitions: personal story tone → professional tone between sections

## Speaking Ladder — Public Speaking Progression (NEW July 2026)

10-step confidence ladder for Brian to overcome shyness and get on stage. Table: `altair.speaking_ladder`.

Steps:
1. Record alone (5-min video, delete bad takes)
2. Post pre-recorded video
3. Voice-only (Twitter Space / LinkedIn Audio — no camera)
4. Guest on podcast (someone else drives)
5. Co-host live stream (partner carries energy)
6. Virtual summit talk (pre-recorded + short Q&A)
7. Local meetup (10-20 people, teaching not performing)
8. Small conference panel (3-4 on stage, safety in numbers)
9. Workshop leader (you're the expert, they came to learn)
10. Keynote

Start at Step 1. Meghan tracks progress. No rush. Just rungs.

Speaking is the top-of-funnel for the Playbook: Talk → mention free modules → Systeme.io capture → coaching clients.

## Future Revenue Streams (Queued)

- Short-form video (14/week) + Long-form YouTube (3/week)
- TikTok Shop affiliate
- Multiple vibe-coded sites with affiliate income
- Social media → lead capture funnel
- Daily interaction through email, WhatsApp, social media
- Weekly webinars (Systeme.io for registration + follow-up)

## Web Page Specialist Agent (New — Identified June 15)
A new agent type needed for the ecosystem. Responsibilities:
- Build event landing pages with RSVP forms
- Maintain them across events
- Handle RSVP workflow (form → confirmation → attendance tracking)
- Ongoing maintenance, not one-time builds

## Agent OS Playbook — Revenue Product

A 13-module course teaching Brian's AI automation methodology. Sells Systeme.io naturally, earns affiliate revenue, generates Oliabo leads.

### Revenue Ladder
```
FREE (JV bonus) → REGISTRATION (email capture) → VIRAL UNLOCK (refer 2+2 friends)
→ GROUP COACHING ($47-97/mo) → 1-ON-1 COACHING ($1,000-2,000/mo)
```
5 revenue streams from one product.

### Narrative Spine
Brian's personal story woven through every module: Hospital → burnout → K11 unboxing (RGB fan surprise) → 3am breakthrough → silent desk. "True freedom is built on the infrastructure you control, not the services you rent."

### SEO Specialist Pipeline
New agent feeds Blog Specialist: finds high-volume low-competition keywords → scores by (volume × intent) / competition → delivers content brief → Blog Specialist writes article that dominates SERP.
The content funnel is a template, not just for Oliabo. Copy for every business:
- **Oliabo** (current — June/July focus)
- **Got Backup** (next)
- **Neumi** (after)
- **LifeWise.biz** (after)
- Future businesses

Each gets its own scout brain + content creator voices, but the funnel architecture stays the same.

## Social Media Content Patterns (Teases, Memes, Carousels)

### One-Liner Generation
- Short, punchy, platform-agnostic
- Format: pain point → product is the unspoken answer
- Examples: "Your guests are already taking photos. Might as well collect them." / "QR > 'text me that picture'"

### Meme Concepts (Image Macros)
- Use recognizable formats (Distracted Boyfriend, Drake Hotline Bling, Two Wolves, This Is Fine Dog, Panic!)
- Top panel = old behavior (pain), bottom panel = product-enabled behavior (relief)
- Keep it relatable — the pain should be universal

### Carousel Posts (5-6 slide format)
- Slide 1: State the problem
- Slides 2-4: Escalate the pain
- Slide 5: Introduce the solution
- Slide 6: CTA
    
### Vertical-Specific Teases
- One line per target vertical, tailored to their specific event/situation
- "Your wedding photographer is great. But they can't be at the after-party. Your guests can." (wedding)
- "Every parent at the game has the highlight reel on their phone. Let's fix the distribution problem." (sports)

## Monthly Photo Event (Dogfooding Content Strategy)

A recurring social media campaign where Brian uses a product (typically MemoryPlace) himself, creating content AND selling the product by example.

### Monthly flow
1. Post a QR code/link to all platforms with a theme
2. Followers scan + upload photos matching the theme
3. Brian curates the best submissions
4. Posts gallery: "All collected through one QR code"
5. Rinse and repeat with a new theme

### Why it works
- Zero pitch required — participants experienced the product
- Curated gallery = evergreen content
- By month 3, participants naturally ask "how do I do this for MY event?"
- Creates ownership feeling: "My photo is in Brian's gallery"

### Agent's role in execution
- Suggest theme 7 days before launch
- Draft all social posts
- Generate QR display templates
- Track submissions, highlight best for curation
- Draft results post at end of month
- After 3 months, identify participants to pitch directly

### Sample Year-1 Themes
Month 1: Show me your workspace
Month 2: Best sunset in your city
Month 3: Pets being pets
Month 4: Something that made you laugh today
Month 5: Favorite summer memory
Month 6: Holiday decorations

## Video Content Strategy

Repurpose existing blog content into short-form video formats:

| Format | Duration | Purpose |
|--------|----------|---------|
| Product demo | 30s | Show the product in action (scan QR → upload → done) |
| Pain point | 15s | Relatable problem statement |
| Comparison | 60s | Product vs competitor (honest, no FUD) |
| Testimonial | 30s | Real or hypothetical user story |
| Behind-the-scenes | 60s | "How I sold X subscriptions this month" |

Output to: TikTok, Instagram Reels, YouTube Shorts. 3 short videos per week to start.

## GVO Ecosystem Context

Got Backup is one piece of the GVO (Global Virtual Opportunities) product suite. Multiple entry points, one binary 2x infinity compensation structure:

- **Got Backup** ($9.97/mo) — cloud storage, front door for backup buyers
- **MarkoMax** — social media content planning and AI creation tool (Joel, Yeve, Mike developing). Also a potential front door.
- **Memory Place** — part of the GVO ecosystem bundle
- **Pro tier** bundles Memory Place + more autoresponder subscribers + MarkoMax

All share the same 2x binary compensation structure. Frame Got Backup as the easiest entry point.

## Got Backup Content Priority (in order)
1. Privacy / AI training on your data — the big differentiator
2. Zero-knowledge encryption explained for non-technical readers
3. Comparison: Got Backup vs Dropbox/iCloud/Google Drive
4. Real estate agent angle (mobile, client files, confidential data)
5. Professional data security (lawyers, doctors, accountants)
6. Family backup (one price, whole family)
7. The Texas data center story (owned, generators, 26 years)
