---
name: vp-content-strategies
description: Content strategy patterns for VP-level agents — content funnel architecture, model utilization (Penny/Morpheus/Shakespeare), Oliabo marketing plan, AEO structured data, hub-and-spoke social distribution, and the 1:10 content repurposing model.
category: deal-desk
tags: [strategies, vp, content, marketing, funnel, models, oliabo]
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# VP Content Strategies

## Overview

Content strategy patterns for VP-level agents. Covers the content funnel architecture, model utilization across Penny/Morpheus/Shakespeare, the Oliabo marketing plan, AEO structured data strategy, hub-and-spoke social distribution, and the 1:10 content repurposing model.

**Design philosophy:**
- NOT DealsDesk-specific — applicable to any content-driven VP agent
- NOT Oliabo-specific — about how to think about content, not what to think about
- Reusable — any agent can load it with `skill_view(name='vp-content-strategies')`
- Includes the full Oliabo marketing plan with 6-month roadmap
- Includes the model utilization plan (Penny → Morpheus → Shakespeare)

---

## The Content Funnel Architecture

### The Stack

```
Medium (teaser, algorithm reach)
  └── links to → Substack (long-form, subscriptions)
                    └── feeds → Niche Blogs (SEO, owned domains)
                                    └── points back to Substack + socials
```

### How It Works

#### Medium
- Short, punchy teaser articles. 300-500 words.
- Purpose: reach via Medium's algorithm + built-in audience
- Limited slots per week — competitive, agents pitch the Content Specialist
- Links point to Substack for the full long-form article

#### Substack
- Long-form, high-value articles. 1500-2000 words.
- Purpose: build email subscriber list, deep content, monetization
- Minimum 1 killer article per week per topic
- This is where the real content lives — people subscribe here

#### Niche Blogs
- Owned domains targeting specific keywords (e.g. for Got Backup)
- SEO play — capture search traffic
- Point back to Substack and social media channels

---

## Agent Workflow: Pitching Content

1. Any marketing/scout agent with an article idea → pitches to the **Content Specialist**
2. Content Specialist vets against: buyer intent, SEO potential, Medium algorithm fit
3. If it earns a Medium slot → written as a teaser linking to Substack
4. Full deep-dive version goes on Substack
5. Niche blog version (if applicable) links to Substack

### Brian's Content Rule: One Article at a Time

**Critical — Brian does NOT want 10 article ideas. He wants the ONE best. Every single time.**

Workflow:
1. Brainstorm 15-20 angles **internally** — Brian never sees the rejects
2. Vet each against: search volume, competition level, buyer intent (would a reader buy?)
3. Pick ONE winner — be ruthless. Only the strongest survives.
4. Present Brian with just that one: title, keywords, outline, why it wins

### For big launches — iterative re-hash:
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

---

## Agent / OS Division of Labor

### The Core Principle

**Agents generate ideas and strategy. The OS content factory executes production.**

This is the fundamental division of labor in the SuccessBrian OS ecosystem:

| Role | Agent | OS Content Factory |
|------|-------|-------------------|
| **Generates** | Video ideas, content angles, market opportunities | — |
| **Produces** | — | Voice cloning, video editing, compilation, publish-ready output |
| **Decides** | What to make, who it's for, which platform | — |
| **Executes** | — | How to make it, technical production, quality control |

### Agent Responsibilities (Idea Generation)
- Spot market opportunities and content gaps
- Generate video ideas and content angles
- Identify what needs to be produced and for which platform
- Flag opportunities and route them to the content factory
- Verify the output meets standards before publishing

### OS Content Factory Responsibilities (Execution)
- Take agent-generated ideas and flesh them out into production-ready content
- Clone voices using clonevoices.ai (Paul Ponna)
- Edit and compile video using CapCut/FFmpeg
- Generate 10 platform outputs simultaneously (SEO blog, email newsletter, Twitter thread, LinkedIn post, Substack, Medium teaser, podcast script, Shorts script, AEO markup, email capture)
- Route finished content to the appropriate publishing pipeline

### Workflow
```
Agent discovers opportunity → Agent generates idea → Agent routes to OS content factory
        ↓
OS content factory receives idea → Clones voice → Edits video → Compiles → Publish-ready output
        ↓
Agent verifies quality → Agent approves → Content goes live
```

**Pitfall:** Agents should NOT spend time on technical production (voice cloning, video editing, FFmpeg compilation). That's the OS content factory's job. Agents focus on ideation, strategy, and quality verification.

---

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

---

## AEO Structured Data > Keyword Spam Blogs

The 2018 model of 100 keyword-stuffed WordPress blogs is dead. AI answer engines (Perplexity, Gemini, SearchGPT) replaced Google's ten blue links. They cite sources with structured data, entity citations, and fact-dense comparison tables.

**New approach:** Each blog is a hyper-specific authoritative micro-node with JSON-LD structured data, original benchmarks, comparison tables. Answer engines index these as primary sources.

---

## Hub-and-Spoke Social Distribution

NOT 50 posts/day on one profile (account-burning). Instead:
- **Hub:** 3-5 high-signal authoritative posts/day on primary brand account
- **Spokes:** 10-15 automated satellite/affiliate niche feeds doing variation testing
- Winners graduate to hub. Losers stay siloed.
- Satellites test hooks, formats, and niches without risking the core brand.

---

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

The 1:5 ratio was a target; the popularity-based model is the actual approach.

---

## Asset Library — Build Forward, Not Per Video

Stop creating every video from scratch. Build a reusable modular asset library:
- Intro/outro templates, lower thirds, transitions
- Explainer graphics, architecture diagram templates
- B-roll segments (Veo-generated daily, stored and tagged)
- Hook clips, common explanations of key concepts

Every new video pulls 70% from the library and generates 30% new. The library compounds over time — production gets faster and quality gets higher.

---

## Competitive Moat — Proprietary Data

LLMs can generate infinite generic commentary. They cannot fabricate:
- Real hardware benchmarks from the Xeon fleet
- Automation failure logs with exact error chains
- Cost-per-lead metrics from live Oliabo campaigns
- Pipeline throughput numbers from production systems

Publish this real data. Answer engines cite it as primary sources. Competitors cannot replicate it. This is the uncopyable moat.

---

## Platform-Specific Content Physics (2026)

| Platform | Ranking Signal | Winning Format | Fatal Mistake |
|----------|---------------|----------------|---------------|
| YouTube | Watch time + retention curve | Deep-dive screen-shares | Slow intros, stock B-roll |
| LinkedIn | First-hour dwell + comments | Contrarian case studies, carousels | External link in body |
| X/Twitter | Bookmarks + reply velocity | Dense technical breakdowns | Hashtag stuffing |
| Shorts/Reels | Loop rate + 3s completion | Visual hook + text-on-screen | Watermarked reposts |
| AI Engines | Citations + structured tables | Fact-dense comparison matrices | Fluffy intros without data |

---

## 24-Hour Sprint — Prove the Factory

To validate the entire architecture without getting bogged down:
1. **Hours 0-4:** One Systeme.io/FlexiFunnels landing page with a proprietary lead magnet
2. **Hours 4-8:** n8n webhook pipeline on VPS — capture leads → ClientForce + Hiro.fm
3. **Hours 8-16:** One 20-minute YouTube screen-share walkthrough with diagrams and timestamps
4. **Hours 16-24:** Clip 5 Shorts, publish AEO blog post, trigger email/WhatsApp nurture sequence

One sprint proves the entire concept. Then scale.

---

## Model Utilization Plan

### The Three Models

| Model | Role | Hardware | When to Use |
|-------|------|----------|-------------|
| **Penny** (Qwen 2.5 7B Q6) | Fast extraction | RTX 3060 12GB, ~8GB VRAM | Sitemap N-gram extraction, KGR keyword extraction, metrics prep, research assistant, content brief outlines, SEO keyword clustering |
| **Morpheus** (Qwen 2.5 14B Q6) | Deep analysis | RX 780M 16GB, ~11GB VRAM | Topic cluster analysis, intent mapping, competitor gap analysis, optimization recommendations, content brief refinement, KPI analysis |
| **Shakespeare** (llama3.3:70b-instruct-q4_K_M) | Final content production | x86 server, 50GB+ RAM, Ollama | Article drafting, Substack posts, email sequences, FlexiFunnels copy, content brief finalization |

### The Data Flow

```
Competitor Sitemap
    → Penny extracts N-grams (fast, 32K ctx)
    → Morpheus analyzes patterns and finds gaps
    → KGR calculator identifies low-competition keywords
    → Morpheus maps intent and clusters topics
    → Penny extracts 8K context chunks from research data
    → Morpheus does deeper analysis on those chunks
    → Shakespeare writes the article (24K ctx)
    → Article goes to Substack / FlexiFunnels
```

### Model Selection Cheat Sheet

```
Task: Extract data from large text → Penny
Task: Analyze patterns in data → Morpheus
Task: Write content from analysis → Shakespeare
Task: Classify simple items → Penny
Task: Complex reasoning → Morpheus
Task: Publish-ready output → Shakespeare
```

### RAM Budget

| Model | RAM | When Used |
|-------|-----|-----------|
| Penny | ~4 GB | Always running (lightweight) |
| Morpheus | ~12 GB | Analysis tasks |
| Shakespeare | ~50 GB | Article writing (scheduled) |

---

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

---

### Oliabo Community Site & Blogging Unit Architecture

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

### Blog Architecture: Multiple Topics Per Blog

Each blog can have multiple relevant topics — as long as all topics are relevant to that blog's core subject. The goal is 50,000+ views per blog site, not per individual topic. Topics are grouped under blogs by thematic relevance, and the blog as a whole accumulates traffic from all its topics.

**Got Backup** is a topic area for blogging. The goal is to attract Got Backup customers and distributors into the ecosystem through relevant content.

**Topic-to-Blog Mapping:** Topics are assigned to blogs based on thematic relevance. A blog about AI hardware infrastructure might host topics on DDR3 inference, EPYC builds, GPU benchmarks, and model/task workflows — all relevant to that blog's core subject.

---

### Substack Editorial Engine (Added Jul 2026)

The OS now acts as Editor-in-Chief & Performance Director for Substack publishing. Rather than letting individual agents post directly, the OS manages a closed-loop publishing pipeline:

```
[ Contributor Agents ] ──► [ substack_draft_pool ] ──► [ OS Editorial Daemon ] ──► [ Substack Gateway ]
 (content-factory,          (Pending Drafts)            (Ranks by Offer EPC)         (UTM Injection & Post)
  oliabo-lead, etc.)                                             │                              │
                                                                 ▼                              ▼
[ Revenue Feedback ] ◄── [ Conversion Webhooks ] ◄────────────┴────────────────────── [ Single Substack ]
 (EPC / Lead Stats)       (FlexiFunnels/Systeme.io)
```

### OS Publishing Director (Added Jul 2026)

The OS Publishing Director is the centralized publishing engine that manages posting to **both Substack and Medium**. VP agents drop raw Markdown and the OS handles all strategy, formatting, and platform-specific publishing.

**Architecture:**
```
[ Agent drops raw Markdown via A2A ]
        │
        ▼
  webhook_router.py (content:ready route)
        │
        ▼
  os_content_queue (public schema)
        │
        ▼
  os_publishing_director.py (scheduled via cron)
        │
        ├──► Apply AEO/SEO formatting (FAQ blocks, schema markup, headers)
        ├──► Inject dynamic CTA based on offer_performance_matrix EPC
        ├──► Inject UTM tags into all outbound links
        ├──► Publish to Substack (primary)
        └──► Publish to Medium (syndication with canonicalUrl → Substack)
```

**Key Design Decisions:**
- Agents don't need to know strategies — they just drop raw Markdown. The OS handles CTA placement, SEO formatting, and UTM tagging centrally.
- Medium gets `canonicalUrl` pointing to Substack — drives traffic to your primary platform without duplicate content penalties.
- Revenue-weighted CTAs — the highest-EPC offer's CTA block is automatically appended.
- AEO formatting is automatic — FAQ blocks, schema markup, and meta descriptions are generated from the content, not the agent.

**Unified Content Queue (`public.os_content_queue`):**
| Column | Purpose |
|--------|---------|
| `content_id` | Auto-incrementing primary key |
| `source_agent` | Which agent submitted the content |
| `target_ecosystem` | The ecosystem this content targets |
| `raw_markdown` | The raw Markdown content from the agent |
| `suggested_title` | Title proposed by the agent |
| `seo_keywords` | Keywords passed from the content factory |
| `status` | queued → formatting → published → failed |
| `publish_to_substack` | Whether to publish to Substack |
| `publish_to_medium` | Whether to publish to Medium |
| `created_at` | When the content was queued |

**Agent Workflow — The "Drop and Forget" Method:**
```python
# How an agent drops content for the OS to handle
broker.publish(
    topic="intel.content.ready",
    payload={
        "ecosystem": "oliabo",
        "title": "Glutathione vs. Traditional Supplements",
        "markdown": draft_body,
        "keywords": ["cellular health", "bioavailability"]
    }
)
```

The webhook router picks up that message and drops it into `os_content_queue`. The OS takes over from there — no agent needs to learn platform-specific publishing strategies.

### Medium Syndication Strategy (Added Jul 2026)

The OS Publishing Director pushes content to Medium as a syndicated companion to Substack. This creates a powerful SEO loop:

1. **Primary long-form piece → Substack** (your owned audience, email list, subscriptions)
2. **Teaser or full syndicated copy → Medium** (algorithm reach, new audience discovery)
3. **Medium `canonicalUrl` → Substack URL** (tells search engines Substack is the canonical source, preventing duplicate content penalties while driving traffic back to your primary platform)

**Medium API Integration:**
```python
# Medium REST API — canonicalUrl points to Substack
requests.post(
    f"https://api.medium.com/v1/users/{MEDIUM_USER_ID}/posts",
    headers={"Authorization": f"Bearer {MEDIUM_ACCESS_TOKEN}"},
    json={
        "title": title,
        "contentFormat": "markdown",
        "content": content,
        "canonicalUrl": substack_url,  # ← Critical for SEO
        "tags": keywords
    }
)
```

**⚠️ PITFALL — Medium canonicalUrl is required for SEO syndication**

Without `canonicalUrl`, Medium's copy is treated as duplicate content by search engines, which can hurt your Substack rankings. Always pass the Substack URL as `canonicalUrl` when publishing syndicated content to Medium.

### AEO/SEO Formatting Engine (Added Jul 2026)

The OS Publishing Director automatically applies AEO/SEO formatting to all content before publishing. This ensures uniform formatting regardless of which agent wrote the content.

**Formatting Rules:**
1. **FAQ blocks** — Convert key points into `<details>/<summary>` FAQ sections that answer engines index as direct answers
2. **Schema markup** — Inject JSON-LD structured data (Article, FAQPage, HowTo) for Perplexity/SearchGPT citation
3. **Meta description** — Auto-generate from the first 160 characters of the content
4. **Header hierarchy** — Ensure H1 → H2 → H3 structure with keyword-rich headings
5. **Internal linking** — Add links to related articles in the same ecosystem

**AEO vs Keyword Spam:**
The 2018 model of 100 keyword-stuffed WordPress blogs is dead. AI answer engines (Perplexity, SearchGPT) replaced Google's ten blue links. They cite sources with structured data, entity citations, and fact-dense comparison tables.

**New approach:** Each blog is a hyper-specific authoritative micro-node with JSON-LD structured data, original benchmarks, comparison tables. Answer engines index these as primary sources.

### Substack Publishing Gateway

Substack lacks an official public posting API. Two methods for publishing:

**Option A (Python Session Token API):** Use session cookies (`substack.sid`) via Python `requests` to submit draft posts to Substack's internal API endpoints (`https://YOUR_SUBSTACK.substack.com/api/v1/posts`).

**Option B (Playwright Headless Automation):** Run a lightweight headless Playwright script on K11/VPS to log in, paste formatted Markdown, assign the proper Substack Section, and hit Publish.

### Key Tables

| Table | Purpose |
|-------|---------|
| `substack_draft_pool` | Pending draft queue with offer targeting |
| `offer_performance_matrix` | Revenue-weighted offer rankings (EPC, conv rate, weight) |

### CLI Commands

```bash
dealsdesk substack queue              # View pending drafts and offer weightings
dealsdesk substack force-publish      # Force publish the top draft
dealsdesk substack track-conversion --offer oliabo --clicks 50 --conversions 3 --revenue 149.97
dealsdesk substack update-weight --offer oliabo --weight 3.00
```

### Revenue-Weighted Scoring

```
Final Score = quality_score × weight_multiplier × recency_penalty
```

- Oliabo (EPC $2.52, weight 3.0x) scores highest → published first
- GotBackup (EPC $1.00, weight 1.0x) → lower priority
- RevoRide (EPC $0.75, weight 0.75x) → lowest priority

### Substack Publishing Gateway

Substack lacks an official public posting API. Two methods:
- **Option A:** Python session token API (`substack.sid` cookies → internal API)
- **Option B:** Playwright headless automation on K11/VPS

### Model Utilization

The content production pipeline uses a multi-agent Shakespeare architecture:

| Agent | Role | Hardware | When to Use |
|-------|------|----------|-------------|
| **Shakespeare Voice** | Synthesis, voice enforcement, media enrichment, interlinking | x86 server, 50GB+ RAM, Ollama | Article drafting, voice enforcement, media enrichment, interlinking |
| **Shakespeare Skeptic** | Adversarial review, finding issues and disputed claims | Same as Shakespeare | Every draft must pass skeptic review |
| **Research agents** | Write 200-400 word subtopic sections | Penny (fast extraction) | Subtopic research and data gathering |
| **Penny** (Qwen 2.5 7B Q6) | Fast extraction, keyword research, metrics prep | RTX 3060 12GB | Sitemap N-gram extraction, KGR keyword extraction, research prep |
| **Morpheus** (Qwen 2.5 14B Q6) | Deep analysis, intent mapping, competitor gap analysis | RX 780M 16GB | Topic cluster analysis, intent mapping, optimization recommendations |

**The Shakespeare Voice/Skeptic Loop:**
```
Research agents write subtopics → Shakespeare Voice synthesizes → Shakespeare Skeptic reviews →
Research agents verify disputed points → Shakespeare Voice rewrites → Shakespeare Skeptic re-reads →
Loop until skeptic loves it → Shakespeare Voice adds media and interlinks → Draft → Brian reviews → Publish
```

**The Data Flow (Research Phase):**
```
Competitor Sitemap
    → Penny extracts N-grams (fast, 32K ctx)
    → Morpheus analyzes patterns and finds gaps
    → KGR calculator identifies low-competition keywords
    → Morpheus maps intent and clusters topics
    → Penny extracts 8K context chunks from research data
    → Morpheus does deeper analysis on those chunks
    → Shakespeare Voice writes the article (24K ctx)
    → Shakespeare Skeptic reviews
    → Article goes through verification loop
    → Article goes to draft → Brian publishes
```

### The Four Channels (Consolidated — Aug 2026)

Brian consolidated to 2 social platforms only. No fragmentation.

| Channel | Role | Ownership | Priority |
|---------|------|-----------|----------|
| Substack | Shared blog, Oliabo Section | Brian Lathe (shared) | High — content hub |
| Medium | Teaser posts, drive to Substack | Brian Lathe (successbrianhub) | High — most important teasers |
| X/Twitter | Technical threads, deal alerts | Brian Lathe (1 account) | High — technical audience |
| Instagram | Visual builds, setup photos | Brian Lathe (1 account) | Medium — visual audience |
| Niche Blogs | Full control, own the narrative | Oliabo (owned 100%) | Medium — build over time |

**Consolidated Social Media Rule:** 1 X account, 1 Instagram account. No fragmentation. Both platforms allow unlimited followers. Map the landscape thoroughly before posting.

### How They Connect

```
Medium Teaser (300-500 words)
    → Canonical link → Substack Oliabo Section (full article)
        → FlexiFunnels Registration (primary CTA)
            → Dr. Jerry Zoom Call
                → Leadership Distributor Path

Niche Blog (full article)
    → Internal link → Substack Oliabo Section
        → FlexiFunnels Registration (primary CTA)

Social Media (engagement)
    → Link → Substack Oliabo Section or Medium teaser
        → FlexiFunnels Registration (primary CTA)
```

### Weekly Cadence

| Day | Action | Channel | Model |
|-----|--------|---------|-------|
| Monday 9am | Publish full article | Substack Oliabo Section | Shakespeare |
| Monday 10am | Publish teaser | Medium | Shakespeare |
| Tuesday | Dr. Jerry Zoom call | Live event | — |
| Wednesday | Social media promotion | Social media | Penny + Morpheus |
| Friday 5pm | Weekly KPI report | Internal | Morpheus |

### Six-Month Roadmap

| Month | Focus | Key Question |
|-------|-------|--------------|
| August (Month #1) | Foundation | What's the baseline check? |
| September | Learning | What drove the check? |
| October | Iteration | What's the top driver? |
| November | Acceleration | Can we improve the top driver? |
| December | Push | Are we trending up? |
| January | Pattern Recognition | What's working consistently? |

### Key Targets

| Metric | Target |
|--------|--------|
| FlexiFunnels registrations/month | 2,000+ |
| Substack articles/week | 1 (4/month) |
| Medium teasers/week | 1 (4/month) |
| Niche blog articles/month | 2-4 |
| Social posts/week | 5-7 |
| Distributor conversion rate | 10% |
| Commission check | $100,000/month |
| Monthly visitor target | **150,000/month** (upgraded from 50K) |
| Additional affiliate income | On top of Oliabo commissions |
| Social media monetization | Additional income from social channels carrying Oliabo content |

### The Rule

The monthly commission check is the final metric. Everything else is input data. At the end of each month, measure analytics against the check. Whatever drives the check the most — that's where we push harder.

---

## Product-First Rule for Got Backup Content

When writing about Got Backup, lead with the PRODUCT, not the business opportunity:
- "Here's better backup for less money"
- The 75% payout MLM commission is secondary — only mention if they ask or show interest
- The product sells itself at $9.97/mo with zero-knowledge encryption

---

## Affiliate Content Loop

Launches from affiliate-launch-intelligence that pass vendor vetting feed the content funnel. When Brian approves a tool for promotion:

1. **Blog post** — "Why I Use [Tool] as a Network Marketer" — genuine review from real usage
2. **Short video** (60-90s) — Demo showing the tool in Brian's actual workflow
3. **Social posts** (3-5) — Teasers across platforms, each with affiliate link
4. **Email** — To warm list via Systeme.io: "Found a tool network marketers need"

Key: **Brian should actually use the tool.** If he wouldn't use it, no content gets created. Affiliate content is back-end — for his engaged customer base, not for cold traffic.

---

### Brian's Voice & Tone Preferences (Mandatory — overrides all other strategy)

These preferences were explicitly corrected by Brian and must be embedded in every content plan and draft. They override the general content funnel architecture.

#### Voice Characteristics
- **Personal struggle is welcome.** Brian has a lot to share about his personal journey. It's authentic and resonates with readers.
- **No hype anywhere.** Never use exaggerated claims, superlatives, or sales-pitch language.
- **Straight facts and truth.** Lead with data, benchmarks, and verified information. Be honest about what works and what doesn't.
- **Easy for everyone to read and follow.** Clear language, logical structure, no jargon without explanation.
- **Can cover intense topics.** Brian doesn't shy away from hard subjects. The tone stays factual even when the topic is heavy.
- **Brian is the author.** Even if AI-generated, the content must have Brian's voice. Use Gemini voice examples as reference. Shakespeare Voice is the agent responsible for enforcing this.

#### Tone & Narrative
- **No flip narrative.** Do not frame content around hardware flipping or "we bought cheap and sold high." The business is AI infrastructure and hardware expertise, not flipping.
- **No struggle story.** Do not narrate the personal journey of building the hardware (I spent months searching for parts, the struggle was real). Brian corrected this explicitly — the focus is on the hardware and its AI capabilities, not the build story.
- **Authoritative, data-driven tone.** Lead with benchmarks, specs, and verified data. Write as an expert, not a salesperson.
- **Be nice.** Professional and helpful, not pushy. Never say "buy shit from me" or use aggressive sales language. The content should educate and demonstrate expertise, not pressure.

#### Social Media Consolidation
- **1 X account and 1 Instagram account only.** Brian explicitly wants consolidated social media presence — no fragmentation across multiple accounts. Both platforms allow unlimited followers.
- **Social media mapping is a priority.** Brian wants "a lot of work" mapping everyone out on X and Instagram. This is a dedicated, thorough effort — not a quick check.
- **Mapping comes before content creation.** The enrichment specialist agent handles social media mapping; content creation follows the mapping results.

#### Enrichment Specialist Agent
- **Oliabo Lead is freed from enrichment work.** The enrichment specialist agent (profile: enrichment-specialist, gateway 18089) handles all enrichment and social media mapping for X and Instagram. Oliabo Lead focuses exclusively on Oliabo campaigns.
- **Enrichment specialist reports to meghan-alpha.** It handles social media mapping, lead enrichment, and competitor intelligence.

#### Topic Focus
- **AI infrastructure focus.** When the topic is AI, talk about the hardware that enables it — GPUs, CPUs, RAM, platforms, benchmarks. The hardware is the story; the AI applications are the context.
- **DDR3 inference / hardware-AI builds** is the current approved topic direction (Aug 2026). Future topics follow the same pattern: hardware-first, AI-applications-second.

#### Content Review Process
- **Verify one by one.** Brian wants to review and approve content ideas, channels, and blog counts individually — not as a batch. Present each idea for verification before moving to the next.
- **Present 2-3 ideas at a time.** When showing blog ideas or options to Brian, group them in batches of 2-3 for review. This is Brian's preferred review cadence for blog topic presentations.
- **Channel mix must be approved.** The number of blogs per channel, the platform mix, and the priority ordering all require Brian's explicit sign-off before DealsDesk begins drafting.
- **Give DealsDesk the go-ahead explicitly.** Use the content planning directive format (see references/content-planning-directive.md) to formally authorize DealsDesk to begin research and drafting for a specific topic.

#### Blog Consolidation Rule
- **One comprehensive guide beats multiple thin articles.** When multiple blog ideas cover the same topic (e.g., DDR3 vs DDR4, DDR3 vs DDR5, DDR3 vs LPDDR5), consolidate them into a single comprehensive guide that covers all variants. The consolidated guide gets a higher SEO score and more traffic than three separate thin articles.
- **Consolidation process:** Identify overlapping topics, merge into one guide, remove the redundant entries from the publish queue, rebuild SEO rankings. The consolidated guide should cover all variants in one authoritative piece.
- **Traffic targets:** Aim for 15K+ monthly visits per blog. 50K+ is the long-term goal with consistent SEO execution, backlinks, and 6-12 months of growth. Hardware/AI blogs have the highest traffic potential.
- **Current results:** 3 blogs at 15K+ (chip/platform at 16K, AI homelab at 18K, hardware build at 20K). 65 consolidated blogs total on Hostinger Cloud Starter.

### Content Planning Directive Format
When authorizing DealsDesk to plan content for a topic, use this directive format:
```
TOPIC: <topic name>
CHANNELS: <comma-separated list of channels to activate>
BLOGS_PER_CHANNEL: <number>
TONE: authoritative, data-driven, no flip narrative, no struggle story
FOCUS: <AI hardware infrastructure>
### The Rule

The monthly commission check is the final metric. Everything else is input data. At the end of each month, measure analytics against the check. Whatever drives the check the most — that's where we push harder.

---

## Monetization Agent

The monetization agent uses the `blog_manager` database schema for tracking all affiliate programs, outreach, relationships, and usage across all blogs. This is the single source of truth for monetization data.

### Tables (blog_manager schema)

| Table | Purpose |
|-------|---------|
| `affiliate_programs` | Registered affiliate programs (Oliabo, Got Backup, Surf Shark, Le-Vel, Neumi, Systeme.io, etc.) |
| `affiliate_outreach` | Outreach campaigns and contact tracking |
| `affiliate_relationships` | Relationships between blogs and affiliate programs |
| `affiliate_usage` | How affiliate links are used across blog content |
| `monetization_guidelines` | Rules and policies for monetization content |

### Views

- `monetization_dashboard` — Aggregate view of all monetization metrics
- `blog_monetization` — Per-blog monetization breakdown

### Idea Tracking

Each blog idea in `blog_manager.ideas` has `affiliate_programs`, `monetization_status`, and `revenue_target` ($5000 default) columns.

---

## Social Media Monetization

Additional revenue stream from monetizing social media channels that carry Oliabo content. Workflow integration with the content funnel is pending user definition.

### Current Status

- Social media channels: 1 X/Twitter account, 1 Instagram account (consolidated from broader mapping)
- Monetization approach: Affiliate income through social channels carrying Oliabo content
- Workflow: TBD by user — how should social media content feed blogs and vice versa?

### Key Question (Pending)

How should social media content and blog content interact for monetization? Should social posts drive blog traffic? Should blog content be repurposed for social? How is affiliate attribution tracked across channels?

---

## MLM Blog Architecture

The blog ecosystem includes a dedicated set of MLM/Network Marketing blogs alongside the tech/hardware blogs. These are separate from the AI infrastructure blog and serve the Oliabo community and affiliate ecosystem.

### Blog Categories

| Category | Blogs | Purpose |
|----------|-------|---------|
| **MLM/Network Marketing** | Oliabo community site, Got Backup (w/ Surf Shark affiliate), Le-Vel myfresh meals, Le-Vel products, Neumi (glutathione health), AegeanVedaFlow, Millionaire Man Cave, General Network Marketing | Community building, distributor recruitment, product promotion |
| **Tech/Hardware** | DealsDesk hardware + AI infrastructure, AI workflows (n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL) | Hardware deals, AI infrastructure guides, tool reviews |
| **Crypto** | Harbor Hashrate | Crypto mining/hosting content |
| **Tools/Software** | Systeme.io, Business Stack | Marketing tool reviews, funnel building |

### Key Distinctions

- **DealsDesk is NOT a blog topic** — it oversees hardware builds + AI infrastructure blog content but is not itself a blog
- **Mavity is an agent, not a blog** — it's the Telegram bot infrastructure
- **Core 4 Solutions is NOT a blog topic**
- **Surf Shark is an affiliate program, not a blog** — it's promoted within the Got Backup blog
- **Neumi = glutathione health MLM, NOT crypto trading**
- **AnythingLLM** (not "EverythingLLM") — AI knowledge base tool
- **n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL** = AI workflows blog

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

---

### Blog Architecture: 100 Unique Blogs

Brian wants **100 unique blogs**, each capable of generating 50,000+ visitors per month within 6 months. Each blog has its own unique SEO phrase pool (20-75 phrases per blog). This is thousands of SEO ideas total, not 100.

**Key distinction:** 100 blogs ≠ 100 SEO topics. Each blog is a standalone site with its own topic pool, SEO strategy, and revenue target.

### Blog Count & Revenue Targets

| Metric | Target |
|--------|--------|
| Total blogs | 100 unique blogs |
| Monthly visitors per blog | 50,000+ (floor, not ceiling) |
| Monthly visitor goal (updated) | **150,000** per blog |
| Affiliate revenue per blog | $5,000/month |
| Oliabo monthly commissions | **$100,000/month** |
| Additional affiliate income | On top of Oliabo commissions |
| Social media monetization | Additional income from social channels carrying Oliabo content |

### Blog Management System — Self-Contained

The blog management system is a **self-contained unit** with its own goals, projects, and tasks. It functions independently based on input from the ecosystem.

**SBOS relationship:** SBOS monitors ecosystem-wide financial goals. If an ecosystem area isn't meeting its goals, SBOS can signal to the blog system that more blogs or more traffic is needed. But SBOS does NOT give specific management suggestions. The blog system makes its own management decisions.

**Pitfall:** Do not let SBOS micromanage the blog system. SBOS is a signal source, not a management layer. The blog system owns its goals, content calendar, and publishing decisions.

### Monetization Agent — blog_manager Schema

The monetization agent uses the `blog_manager` schema in `ecosystem_central` to track all affiliate relationships. Tables: `affiliate_programs`, `affiliate_outreach`, `affiliate_relationships`, `affiliate_usage`, `monetization_guidelines`. Views: `monetization_dashboard`, `blog_monetization`.

### Blog List (14 Confirmed + 86 to Generate)

**MLM/Network Marketing (7):** Oliabo community site, Got Backup (+ Surf Shark), Le-Val myfresh meals, Le-Val products, Neumi (glutathione health MLM), AegeanVedaFlow, Millionaire Man Cave, General Network Marketing.

**Tech/Hardware (2):** DealsDesk (hardware builds + AI infrastructure), AI Workflows (n8n, AnythingLLM, A2A hub, OpenClaw, Hermes agents, Python, PostgreSQL).

**Crypto (1):** Harbor Hashrate.

**Tools/Software (2):** Systeme.io, Business Stack.

**General (1):** General Network Marketing.

**Finance (1):** Driving Dollars Digest (stocks, options, covered calls, forex, real estate liens).

**86 more blogs needed** — generate based on ecosystem systems, AnythingLLM workspaces, vibe-coded sites, agent conversations, and Brian Lathe's unique strengths.

### AegeanVedaFlow.com — Single Community Site (Corrected)

AegeanVedaFlow.com is ONE site, not two. It is a community website for people who joined Brian in either Oliabo, Neumi, or Got Backup. The site takes members to the next level — being "all in":

- **Oliabo:** Prima autoship + 2 bottles of EVOO monthly
- **Neumi:** 2 bottles of nutriswish monthly (glutathione)
- **Got Backup:** Subscribed

The $30/mo AegeanVedaFlow.com membership promotes these 3 businesses together with Le-Val My Fresh Meals. Members also hear about Google Pixel phones and watches Brian promotes, plus other affiliate businesses.

The site's core focus is **glutathione** — how Neumi's nutriswish provides it and Oliabo's prima makes it stronger. This is the unifying theme for the AegeanVedaFlow blog cluster.

**Pitfall:** Do not create two separate AegeanVedaFlow blogs. One site, one community, one glutathione-focused narrative. The "community" and "holistic health" angles are the same site, not separate blogs.

### Oliabo Content Topics (10 Topics)

| # | Topic | Category |
|---|-------|----------|
| 1 | PRIMA product | product |
| 2 | Business opportunity | opportunity |
| 3 | Company leaders | leadership |
| 4 | Dr Jerry Zoom | event |
| 5 | Community testimonials | community |
| 6 | EVOO product | product |
| 7 | Flex product | product |
| 8 | Lidy Edina | event |
| 9 | Wellness line | product |
| 10 | Viso Luxe product | product |

Products: PRIMA, Flex, Viso Luxe, EVOO. `recruit_drive` is a campaign tag, not a content topic.

### Content Generation Pipeline — Multi-Step Quality Loop

1. **Research** — Multiple agents write 200-400 word subtopic sections
2. **Synthesis** — Shakespeare Voice ties sections together, enforces Brian's voice
3. **Skeptic Review** — Shakespeare Skeptic finds issues, disputed points
4. **Verification** — Research agents verify each disputed point with 3+ sources
5. **Rewrite** — Shakespeare Voice rewrites based on verified research
6. **Skeptic Re-read** — Loop until skeptic loves it
7. **Media Enrichment** — Images (Gemini Nano Banana), video clips, info graphics, audio
8. **Interlinking** — Deep links between related articles on the same blog
9. **Draft** — Published to draft status
10. **Brian Review** — Brian reviews and publishes
11. **Popularity-Based Repurposing** — More popular = more content created

**Pitfall:** Do not skip the skeptic loop. Do not let Shakespeare Voice skip verification (3+ sources required).

### What IS and ISN'T a Blog Topic

**IS:** DealsDesk (oversees hardware+AI blog), Oliabo, Got Backup, Le-Vel myfresh meals, Le-Vel products, Neumi (glutathione health MLM), Harbor Hashrate, Network marketing, AI infrastructure+hardware builds (combined), AI workflows, Personal finance (Driving Dollars Digest).

**IS NOT:** Surf Shark (affiliate program, not blog), Mavity (agent, not blog), Core 4 Solutions (not blog topic), AnythingLLM (not "EverythingLLM").

### Quick Reference Card

```
100 UNIQUE BLOGS — each with 20-75 SEO phrases, 50K+ visitors target
150K VISITOR GOAL per blog (upgraded from 50K)
$100K/month Oliabo commission goal
$5K/month affiliate revenue target per blog
Blog management system: SELF-CONTAINED, SBOS signals only
MONETIZATION AGENT: Uses blog_manager schema for affiliate tracking
CONTENT PIPELINE: Research → Shakespeare → Skeptic Loop → Media → Interlink → Draft → Brian Review → Publish
OLIABO TOPICS: PRIMA, Flex, Viso Luxe, EVOO, business opportunity, company leaders, Dr Jerry Zoom, community testimonials, wellness line, Lidy Edina
VOICE: Personal struggle welcome, no hype, straight facts and truth, Brian is the author
AFFILIATE MODEL: Each agent feeds promotions → distributed as banner ads across all blogs
ENRICHMENT SPECIALIST: Ecosystem-wide (not Oliabo-specific), NOT part of blogging unit
```

### Blog Cluster Management — Database Workflow

The blog ecosystem is managed via the `blog_manager` schema in `ecosystem_central`. Use `blog_manager.topic_clusters` for blog identities and `blog_manager.ideas` for individual SEO articles within each blog.

**Tables:**
- `topic_clusters` — Main blog identity (cluster_name, cluster_keyword, description, status, pillar_idea_id)
- `ideas` — Individual articles/SEO topics (title, slug, category, target_keyword, keyword_volume, estimated_traffic, cluster_id, affiliate_programs)

**Management commands:**
```bash
# List all clusters
python3 /home/successbrian/.local/bin/blog_manager.py clusters

# Check cluster count
sudo -u postgres psql -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM blog_manager.topic_clusters;"

# Check ideas count
sudo -u postgres psql -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM blog_manager.ideas;"
```

### Systematic Top-Down Refinement Workflow

When refining the 100-blog list, follow this systematic approach:

1. **Present 2-3 entries at a time** — Brian's preferred review cadence for blog topic presentations
2. **Show clear distinctions** — For each entry, explain what makes it unique vs. similar entries
3. **Identify duplicates** — Look for entries that cover the same topic, brand, or concept
4. **Merge sub-topics into parent blogs** — CampassOrbit sub-topics (housing, jobs, alumni) belong under the main CampassOrbit blog, not as separate clusters
5. **Remove duplicates and low-quality entries** — Delete entries that are copies or don't have clear visitor targets
6. **Generate replacements** — Fill gaps with genuinely unique ideas tied to Brian's ecosystem
7. **Verify count** — Always confirm the total is exactly 100 after changes

**Pitfall:** Do not create multiple entries for the same brand or concept (e.g., AegeanVedaFlow = one site, not two; systeme.io = one site, not two; Driving Dollars Digest = one site, not multiple). Each brand gets ONE blog cluster with sub-topics as ideas within that cluster, not separate clusters.

### Duplicate Detection and Consolidation

When auditing blog clusters for duplicates:

**Signs of duplicates:**
- Same brand name with different keywords (e.g., "Oliabo Community" vs "Oliabo Leadership" vs "Oliabo Prima Autoship")
- Same concept described differently (e.g., "All In Club" vs "AegeanVedaFlow")
- Sub-topics masquerading as separate blogs (e.g., CampassOrbit Housing, CampassOrbit Jobs, CampassOrbit Alumni — these are articles under the CampassOrbit blog)
- Overlapping affiliate programs with similar descriptions

**Consolidation process:**
1. Identify the primary/strongest entry for each brand or concept
2. Merge sub-topics into the parent blog as ideas (not separate clusters)
3. Move ideas from deleted clusters to the surviving cluster
4. Delete the duplicate/weak entries
5. Generate unique replacements for any slots lost in consolidation
6. Verify total count remains at 100

**Pitfall:** Before deleting a cluster, check if it has ideas attached (foreign key constraint). Delete ideas first, then the cluster. Or update the ideas to point to the surviving cluster.

### Business Model Accuracy — Key Corrections

These business model facts must be reflected in blog descriptions:

- **AegeanVedaFlow.com** = ONE site, not two. Community website for Oliabo/Neumi/Got Backup members. $30/mo for serious membership (prima autoship + 2 EVOO, 2 nutriswish, Got Backup). Free affiliate program available with limited pay. Glutathione focus: Neumi nutriswish provides it, Oliabo prima makes it stronger.
- **systeme.io** = ONE site, not two. All-in MLM CRM platform.
- **Driving Dollars Digest** = ONE site, not multiple. Personal finance: stocks, options, covered calls, forex, real estate liens.
- **Oliabo** = ONE blog cluster with sub-topics (PRIMA, EVOO, Flex, Viso Luxe, business opportunity, etc.) as ideas within the cluster, not separate blogs.
- **Le-Vel** = ONE blog cluster with sub-topics as ideas.
- **Le-Vel** = ONE blog cluster with sub-topics as ideas.
- **Le-Vel** = ONE blog cluster with sub-topics as ideas.

### Blog Consolidation Rule

One comprehensive guide beats multiple thin articles. When multiple blog entries cover the same topic, consolidate them into a single authoritative cluster. The consolidated cluster gets a higher SEO score and more traffic than multiple thin entries.

**Process:**
1. Identify overlapping entries
2. Merge into one comprehensive cluster
3. Move ideas from removed entries to the surviving cluster
4. Delete the redundant entries
5. Fill any gaps with genuinely unique new entries

---

## Support Files

- `references/content-planning-directive.md` — Template and workflow for authorizing DealsDesk content planning on a specific topic.
- `references/blog-idea-management.md` — Blog idea management system: database schema, management script, publish queue, consolidation rule, traffic targets, mega hardware guide details.
- `references/vp-content-overview.md` — Overview of the VP content strategy architecture.
- `references/blog-cluster-refinement.md` — Systematic top-down refinement workflow, duplicate detection and consolidation process, and business model accuracy corrections for the 100-blog ecosystem.
VIDEO EXTRACTION: /home/dealsdesk/scrapers/video_extractor.py → knowledge_bridge + deal_desk_intelligence
```

---

*This document is maintained by Altair. For questions, check the knowledge bridge or ask in the A2A hub.*
