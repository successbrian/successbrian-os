---
name: content-monolith
description: Content calendar, analytics, AI production for 6 domains.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Content Monolith — Unified Content Management & Production

Central nervous system for all content across 6 domains: Health & Wellness, AI Hardware, Business Tools, Personal Finance & Content, Crypto, Real Estate.

## Tools

| Tool | Path | Purpose |
|------|------|---------|
| `content_mgr` | `~/.local/bin/content_mgr` | Schema, domains, routing, calendar, analytics, CLI |
| `content_producer` | `~/.local/bin/content_producer` | AI content generation — 6 domain personas in Brian's voice |

Schema: `content_monolith.*` in `ecosystem_central` (PostgreSQL). Use `sudo -u postgres psql` for all schema operations.

## The 6 Domains

| Slug | Name | Medium Day | Scope |
|------|------|-----------|-------|
| `oliabo` | Health & Wellness | Mon | Oliabo Prima/EVOO/business, sleep apnea, blood sugar, men's health, weight loss, exercise, health tech. Neumi and Le-Vel are NOT active — do not include. |
| `dealsdesk` | AI & Hardware | Tue | Linux, Xeons vs Epyc, GPU/RAM, local inference, K11 builds |
| `gotbackup` | Business Tools | Wed | Got Backup, Systeme.io, FlexiFunnels, ClientForceIO, Hiro.fm, Blogging/SEO/AEO (rotating) |
| `personalfinance` | Personal Finance & Content | Thu | Stocks, options, covered calls, forex, tax liens + social media + video marketing |
| `crypto` | Crypto | Fri | Arbitrage, mining, Harbor Hashrate, market signals |
| `realestate` | Real Estate | Sat | Wholesaling, tax liens, property scouting |

**Sunday: no Medium post.** Rest day gives every post its full 48-72 hour distribution window.

## Weekly Schedule: Substack First, Then Teaser

Substack long-form publishes the day BEFORE the Medium teaser. Medium `canonicalUrl` points to Substack.

| Publish | Substack | → | Medium Teaser |
|---------|----------|---|---------------|
| Sun | Health & Wellness | → | Mon |
| Mon | AI & Hardware | → | Tue |
| Tue | Business Tools | → | Wed |
| Wed | Personal Finance | → | Thu |
| Thu | Crypto | → | Fri |
| Fri | Real Estate | → | Sat |

Weekend: niche blog posts (Sat: Oliabo + Got Backup blogs; Sun: Crypto + Real Estate blogs).

## Monthly Cadences

**Health & Wellness (oliabo) — 4-week rotation:**
- **Week 1:** Oliabo Prima product focus + autoship CTA
- **Week 2:** General health (weight loss, men's health, exercise, health tech)
- **Week 3:** Oliabo business opportunity, EVOO, distributor journey
- **Week 4:** General health (rotating topic)
- **Week 5 (bonus):** Personal health story — sleep apnea, blood sugar, night shift. Brian's real experiences. Occasional, not weekly — they hit harder when rare.

**Every Substack article:** Natural mention of Tuesday Dr. Jerry Zoom call. Not a hard sell, just present.

## CLI: content_mgr

```
content_mgr init           # Initialize schema + seed
content_mgr status         # Domain stats
content_mgr list           # Content pipeline
content_mgr add <title> <domain>  # Add idea
content_mgr track <id> <platform> <metric> <value>
content_mgr calendar       # Weekly calendar
content_mgr review <id> <comment>  # Review piece (record comment)
content_mgr approve <id>           # Approve reviewed piece
content_mgr reject <id> <reason>   # Reject piece, return to drafting
content_mgr schedule <id>          # Schedule approved piece
content_mgr pending-review         # List pieces awaiting review
content_mgr distribute <id> <platform> [action]  # Log distribution (gated)
```

## CLI: content_producer

```
content_producer week                   # Week's production calendar
content_producer piece <slug>           # Generate Substack + Medium for domain
content_producer review <id>            # Review piece before publish (shows review status)
content_producer list                   # All pieces
```

## Production Pipeline

1. Reads calendar → loads domain persona → calls Sonic
2. Generates Substack long-form (1500-2000 words) with Dr. Jerry Zoom CTA
3. Generates Medium teaser (300-500 words, canonicalUrl → Substack)
4. Stores in `content_monolith.pieces` (status: `drafting`)
5. Auto-assigns to calendar slots
6. Brian reviews before publish — mandatory gate enforced via DB trigger (`trg_review_gate`). Pieces in `drafting` status CANNOT transition to `scheduled` or `published` without an approved review in `content_monolith.reviews`.

## Domain Personas

Each domain has a writer persona with Brian's voice, style, and topics:

- **Health & Wellness:** Personal narrative, Brian's real experience, product as natural solution. Never salesy.
- **AI Hardware:** Lead with benchmarks, show the build, explain tradeoffs. Numbers over hype.
- **Business Tools:** Use-case driven. "Here's how I use X to solve Y." Honest comparisons, include pricing.
- **Personal Finance:** Strategy → math → real results → actionable steps.
- **Crypto:** Opportunity → spread → mechanics → risks.
- **Real Estate:** The deal → the numbers → what worked → takeaways.

## Database Tables (content_monolith schema)

| Table | Purpose |
|-------|---------|
| `domains` | 6 domains with metadata, monthly_cadence |
| `pieces` | Content: title, substack_body, medium_teaser, blog/email/social variants, status, SEO |
| `analytics` | Views/clicks/shares/conversions/revenue per piece per platform |
| `distribution` | Publication log per piece per platform |
| `routing` | Rules: domain → day → platform |
| `calendar` | Weekly calendar generated from routing |

Views: `domain_stats`, `weekly_calendar`, `pipeline`

## SEO Content Pipeline — Keyword → Piece Bridge

Brian's SEO topics (AI, crypto, hardware, forex, stock, server, GPU, NVMe, RAM) come from **`altair.content_ideas.target_keyword`**, NOT `keyword_inventory`. keyword_inventory is mostly MLM competitive intelligence noise (complaints, scam reviews, comp plan aggregation).

### Sources (priority order)
1. **`altair.content_ideas.target_keyword`** — Brian's actual topics, reviewed status → primary source for piece creation
2. **`public.keyword_inventory`** (ecosystem_central) — 389 publishable keywords but mostly MLM noise. Use only for general discovery.
3. **`altair.content_queue`** (blog_lead_review status) → piece creation with domain matching

### SEO Bridge Script
`/home/successbrian/.hermes/scripts/seo_pipeline.py` — runs via content-pipeline cron (2am daily, job f9e86dfaa7a2). Bridges content_ideas → content_monolith.pieces with domain matching, dedup, and daily/weekly limits.

### Keyword Discovery
`/home/successbrian/.hermes/scripts/keyword_discovery.py` — daily 6am cron (d083b0920d29). Discovers keywords from HN API, inserts into keyword_inventory. Currently returns 0 results from HN — needs alternative sources.

### MLM Brand Exclusion List
All MLM brand names (moremito, ultramito, isagenix, plexus, usana, etc.) are EXCLUDED from SEO pipeline to prevent content noise. See `SEO_NICHES` and `MLM_BRANDS` constants in `seo_pipeline.py`.

### ecosystem_central DB Access
Scripts accessing `ecosystem_central` must use `sudo -u postgres psql` subprocess (peer auth). `altair` DB uses `psycopg2` direct connection (successbrian password auth).

## Review Gate — Mandatory Brian Approval

All content must pass through a mandatory review gate before publication. This is enforced at the database level via triggers, not just at the application level.

### Status Flow (Enforced)

```
idea → drafting (AI generates) → review (Brian reviews) → approved → scheduled → published
                              ↘ reject → drafting (rewrite)
```

### How It Works

- **`content_monolith.reviews`** table stores Brian's comments, approval status, and timestamps (one review per piece, UNIQUE on piece_id).
- **Trigger `trg_review_gate`** blocks any `UPDATE` to `pieces.status` that transitions to `scheduled` or `published` unless an approved review exists. Raises an exception if gate fails.
- **Trigger `trg_review_on_status_change`** auto-creates a review record when a piece enters `review` status.
- **`content_mgr distribute`** has an application-level gate that blocks distribution of pieces not in `scheduled` or `published` status.
- **`content_pipeline.py`** cron job (job `f9e86dfaa7a2`, runs 02:00 daily) automates the pipeline: checks stuck drafts (>7 days), lists pending reviews, auto-publishes approved scheduled pieces, enforces gate via DB trigger. No human CLI needed for routine operations.
- **Rollback:** `DROP TRIGGER IF EXISTS trg_review_gate ON content_monolith.pieces;` disables the gate instantly.

### CLI Commands

| Command | Usage | Description |
|---------|-------|-------------|
| `review` | `content_mgr review <id> <comment>` | Record review + comments, set status → review |
| `approve` | `content_mgr approve <id>` | Approve piece (sets reviews.status='approved') |
| `reject` | `content_mgr reject <id> <reason>` | Reject piece, return to drafting |
| `schedule` | `content_mgr schedule <id>` | Move approved piece to scheduled |
| `pending-review` | `content_mgr pending-review` | List pieces awaiting review |
| `review` | `content_producer review <id>` | Display piece + review status |

### Workflow

```bash
# Manual review
content_mgr review 13 "Victim framing violates positive framing policy."
content_mgr approve 13
content_mgr schedule 13
content_mgr distribute 13 medium published

# Daily automation (cron at 2am, job f9e86dfaa7a2)
# content_pipeline.py runs automatically:
# - Reports stuck drafts (>7 days without review)
# - Lists pieces awaiting review
# - Auto-publishes approved scheduled pieces for today
# - Enforces gate via DB trigger (cannot bypass)
```

### Automation

The pipeline runs daily via cron job `f9e86dfaa7a2`:
- **Script:** `/home/successbrian/.hermes/scripts/content_pipeline.py`
- **Schedule:** `0 2 * * *` (2:00 AM daily)
- **Mode:** no-agent (script stdout delivered directly)
- **Deliver:** local
- **Behavior:** Checks scheduled pieces for today, enforces review gate via DB trigger, auto-publishes approved pieces, reports stuck/pending items. No human intervention needed for routine flow.

### Pitfalls

- **Substack first, then teaser.** Medium `canonicalUrl` must point to a live Substack destination.
- **Sunday gap.** 7 posts/week = overlapping distribution windows. 6 with Sunday gap = each gets full runway.
- **Positive framing.** Never write victim narratives (e.g. "The Night Shift Is Killing Me Slowly"). Frame challenges as what Brian OVERCAME — "How I Stay Healthy Working 5:30pm-2am." Content promotes products, expertise, and the Tuesday Dr. Jerry Zoom call. Personal struggle is welcome when it leads to a solution, not when it's the headline.
- **Domain separation.** One article = one domain. No cross-domain articles.
- **Schema permissions.** Use `sudo -u postgres psql`. `successbrian` lacks CREATE SCHEMA.
- **Review gate bypass via distribute.** The `content_mgr distribute` command historically had zero status validation — any piece at any status could be marked "published." Always test gates empirically. See [review gate SQL schema](references/review-gate-schema.sql) for the trigger fix.
- **Direct SQL bypass.** Trigger gate can be circumvented by `DELETE FROM content_monolith.reviews` then `UPDATE pieces SET status='published'`. This is auditable but possible. Monitor review table deletions.
- **Cron grep pitfall.** When checking cron jobs with `hermes cron list | grep`, use `grep -A 5 <name>` because Name and Script fields are on separate lines.

### Automation Script

`scripts/content_pipeline.py` — daily cron pipeline (job `f9e86dfaa7a2`, `0 2 * * *`, no-agent, local deliver):
- Checks stuck drafts (>7 days without review)
- Lists pieces awaiting review
- Enforces review gate via DB trigger
- Auto-publishes approved scheduled pieces for today
- No human intervention needed for routine flow