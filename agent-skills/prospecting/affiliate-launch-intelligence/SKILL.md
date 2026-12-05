---
name: affiliate-launch-intelligence
description: Affiliate launch intelligence — MunchEye scraping, JV page extraction, vendor quality database with bad-actor detection, competitor affiliate intel, launch jacking automation (landing pages, email sequences, SES, affiliate tracking), evergreen SEO content planning, Penny+Morpheus integration, and revenue targeting. Complete system from discovery to commission.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Affiliate Launch Intelligence Pipeline

## Overview

This skill governs the recurring workflow of discovering, vetting, and promoting affiliate product launches. It pairs with the `content-funnel` skill — launches that pass vetting become content (blogs, videos, social media) with affiliate links and bonus offers.

## The Stack (Expanded — Aug 2026)

```
FREE INTEL SOURCES (fed by Custom Search Engine)
  ├── MunchEye Calendar (daily scrape, all 5 pages + evergreens)
  ├── JV Page Auto-Scraper (swipes, banners, OTO map, commission tiers)
  ├── SEC EDGAR (competitor financials if public)
  ├── Wayback Machine (vendor pricing history, honesty verification)
  ├── FB Ads Library (competitor ad spend/intel)
  ├── Reddit/YouTube/X (affiliate sentiment, competitor content)
  └── RSS Feeds (competitor blogs, industry news)
        │
        ▼
  PENNY (Qwen 2.5 7B) — Fast Extraction
  Extracts structured data from all raw sources.
  Standardized JSON output per source type.
        │
        ▼
  MORPHEUS (Qwen 2.5 14B) — Intelligence Discovery
  • Vendor clusters (who works with whom)
  • Niche momentum (what's hot/cooling)
  • Content gaps (underserved reviews)
  • Bad actor detection (PLR rebrands, fake scarcity, shady terms)
  • Competitor mapping (who promotes what, distribution channels)
  • Audience acquisition targets
        │
        ▼
  LAUNCH DECISION ENGINE
  Score 0-100: vendor trust × product quality × 
  competition saturation × audience match × commission ROI
  Output: PROMOTE / SKIP / WATCHLIST / BLACKLIST
        │
        ▼
  LAUNCH JACKING AUTOMATION
  ├── Landing page generator (HTML → Cloudflare Pages deploy)
  ├── Email sequence engine (6-email drip, SES sending)
  ├── Affiliate link tracker (own redirect server)
  ├── Bonus delivery system (auto-detect buyer)
  └── Revenue dashboard (clicks, sales, EPC, ROI)
        │
        ▼
  EVERGREEN CONTENT PLANNER
  ├── SEO gap analysis (winnable keywords)
  ├── Content decay detection (stale reviews)
  ├── Cross-niche opportunity mapping
  └── Content calendar integration
```

## Database Schema (PostgreSQL, people_unified DB)

All launch intelligence lives in the `affiliate_intel` schema on the `people_unified` database:

### Tables

```
affiliate_intel.vendors
  - id, name (UNIQUE), trusted (BOOL), reputation_score, notes
  - first_seen, last_seen, warriorplus_username, jvzoo_url, website_url

affiliate_intel.launches
  - id, vendor_id (FK→vendors), product_name, price, commission_pct
  - launch_date, launch_status (upcoming/evergreen/live/ended)
  - muncheye_url, sales_page_url, affiliate_url
  - evergreen (BOOL), notes, scraped_at

affiliate_intel.creators
  - id, name, platform (youtube/blog/twitter/etc), channel_url
  - email, reach (subscriber/follower count), niche, notes
  - relationship_status (discovered/contacted/connected/JV)
  - first_seen, last_contacted

affiliate_intel.reviews
  - id, launch_id (FK→launches), creator_id (FK→creators)
  - review_url, sentiment, reviewed_at

affiliate_intel.joint_ventures
  - id, creator_id (FK→creators), launch_id (FK→launches)
  - status (exploring/proposed/active/completed)
  - proposed_terms, outcome, created_at
```

### Key queries

```sql
-- Top ticket evergreen products available now
SELECT v.name, l.product_name, l.price, l.commission_pct
FROM affiliate_intel.launches l
JOIN affiliate_intel.vendors v ON v.id = l.vendor_id
WHERE l.evergreen AND l.price >= 97
ORDER BY l.price DESC;

-- Vendors with launches this month
SELECT v.name, l.product_name, l.launch_date, l.price
FROM affiliate_intel.launches l
JOIN affiliate_intel.vendors v ON v.id = l.vendor_id
WHERE NOT l.evergreen AND l.launch_date IS NOT NULL
ORDER BY l.launch_date;
```

## Daily Pipeline (Cron-Based)\n\nSee `references/free-intel-sources.md` for the complete free intelligence source map — every free API and scraping target organized by use case (MunchEye, competitor intel, vendor vetting, SEO/content planning, market intel).

### 6:00am — Launch Discovery
Script: `scripts/launch_intel.py`

- Fetch MunchEye HTML at `https://muncheye.com/` AND evergreens at `https://muncheye.com/evergreens`
- **Calendar format** (upcoming launches): `"DD Mon Vendor: Product $Price at X%"` — parsed with regex
- **Evergreen format** (no dates): `"Vendor: Product $Price"` — different regex, no date prefix
- Parse: vendor, product name, price, commission %
- Heuristic scoring (price, commission rate, AI/traffic keywords, trusted vendor auto-boost)
- Insert into `affiliate_intel.launches` + upsert into `affiliate_intel.vendors`
- Output JSON to `scripts/launch_intel_YYYY-MM-DD.json`

### Calendar regex (Python):
```python
month_pat = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
pattern = rf'(\d+\s+{month_pat}.{{10,200}}?\.)'
```

### Evergreen regex (no dates, different structure):
```python
evergreen = re.findall(r'([A-Z][A-Za-z .&]+?):\s*([A-Z][A-Za-z0-9 .&]+?)\s+\$(\d+(?:,\d+)?)', text)
```

### 6:05am — Database Import
For each launch found:
- Upsert vendor into `affiliate_intel.vendors`
- Insert launch into `affiliate_intel.launches`
- Mark as `evergreen=true` if from Evergreens page
- Auto-promote trusted vendors (see list below)

### 6:15am — Vendor Vetting (manual review flag)
For each new vendor:
- Check WarriorPlus for vendor's past products
- Check JVZoo for vendor history
- Search for vendor name + "review" or "scam" or "legit"
- Score reputation 1-5

Only products from vendors with proven track records get promoted. No poor-quality creator teams.

### 6:20am — JV Page Auto-Discovery + Scraping
For each launch scored PROMOTE or WATCHLIST:
- Auto-detect JV page URL from MunchEye listing (pattern match) or web search fallback
- Load JV page via Playwright (JS-heavy pages common)
- Extract raw page content
- Penny (Qwen 2.5 7B) extracts structured data:
  - Email swipes (5-10 pre-written promotional emails)
  - Social swipes (tweets, FB posts, Instagram captions)
  - Banner URLs (multiple sizes: 728x90, 300x250, 120x600)
  - Commission tiers (front-end %, OTO %, recurring %)
  - OTO map (upsell 1 $X, upsell 2 $Y, downsell $Z)
  - Launch calendar (pre-launch, launch day, cart close date/time)
  - Contest rules (top affiliate prizes)
  - Vendor bio and past launch results
  - Beta testimonials and FAQ
  - Affiliate link format
- Store all in `affiliate_intel.jv_page_data` (JSONB)
- Auto-populate landing page and email templates from swipes

**JV pages are structured differently per vendor** — Penny handles the variation. The key is that vendors WANT affiliates to promote, so they hand us all the marketing materials. Our job is to extract them, personalize them in Brian's voice, and deploy fast.

### 6:30am — Briefing Delivery
Deliver to Brian: top 5-10 launches worth attention, sorted by score.

### Deep Scrape Reference\nFor a full data dump (all MunchEye pages, evergreens, product details), run:\n```bash\npython3 scripts/deep_muncheye_scrape.py\n```\nThis fetches pages 1-5 of the calendar + evergreens page, parses all entries, and populates the `affiliate_intel` schema. As of Jun 15, 2026: **615 launches, 92 vendors, 104 evergreen products.** First run of MunchEye scraper found 73 launches including Abhi Dwivedi's BrowseAgent ($37), ContentReelAI ($67), and Ai VidioZ ($15).\n\n**Known issue:** Product names can be concatenated (multiple calendar entries in one DOM node). Prices and vendor names are accurate; `product_name` may contain trailing data from adjacent entries — clean when using for display.

### Creator/Youtube Intelligence (ongoing — not a cron step)
Goal: find YouTube creators, bloggers, and social media personalities who already promote these products. These are JV partners.

To find creators for a product:
1. Search YouTube: "[product name] review" — note creator names and sub counts
2. Search blogs: "[product name] bonus" — find affiliate review sites
3. Add to `affiliate_intel.creators` with niche and reach
4. Link to product via `affiliate_intel.reviews`
5. Research JV potential (do they JV with other affiliates? Do they have an affiliate program?)
6. Set `relationship_status` so we know who to contact for future JVs

## Product Type Filter: Tools Over Training

**Core principle:** Brian promotes **tools** — software, apps, platforms, SaaS — that network marketers need badly and that Brian himself would use. Not courses, not coaching programs, not info products.

### Why tools?
- People pay for them monthly (recurring commissions)
- Brian can use them himself and speak authentically
- Network marketers have chronic tool needs (CRM, email, SMS, video, funnels, scheduling)
- Evergreen — one review generates commissions for months/years
- Courses are one-and-done; tools are ongoing

### What to look for (in priority order):
1. **Brian would use it** — highest signal. If Brian wouldn't use it, don't promote it.
2. **Network marketers need it** — lead gen, CRM, email marketing, SMS, video creation, funnel builders, calendar scheduling, social media management, content repurposing, affiliate link tracking
3. **Recurring commission** — monthly SaaS subscriptions beat one-time launches
4. **Evergreen availability** — available now, not a one-week launch window
5. **Under $500 entry** — audience can afford to try it

### What to skip:
- PLR content bundles (low quality, low commission)
- Training courses that aren't tools (one-and-done, low trust)
- "Make money fast" schemes (damages Brian's reputation)
- Products under $11 (commission not worth the promotion effort)
- Products from unvetted vendors with no track record

### Scoring bonuses in code:
```python
tool_kw = ["tool","software","builder","generator","automation","app","platform",
           "ai ","lead","funnel","email","sms","text","social","video","calendar",
           "crm","landing","tracker","analytics","scheduler","recurring","monthly"]
if any(kw in product_text for kw in tool_kw):
    score += 1  # Tool bonus

if "recurring" in product_text or "% recurring" in product_text:
    score += 2  # Recurring commission bonus (gold)
```

## Back-End Funnel Context

**Affiliate promotions are back-end monetization, not front-end lead generation.** Brian's actual front door is his own products:

| Product | Price | Role in Funnel |
|---------|-------|----------------|
| Got Backup | $9.97/mo | Entry — low commitment, solves real problem |
| Oliabo Prima | $110/mo | Core — health/wellness, recurring revenue |
| Affiliate launches | $17-900 | Back-end — for engaged customers, not cold leads |

### How it works
1. People buy Got Backup or Oliabo from Brian first (the front door)
2. They love the product, engage with him, build trust
3. To this warm audience, Brian recommends affiliate tools that genuinely help
4. $17 small launches build buying confidence
5. $900 Legacy Builder goes to the warmest, most trusting customers

### Why this matters for the scraper
- We're not looking for lead generation products — we're looking for **tools Brian's existing customers would genuinely benefit from**
- Every recommendation either protects or damages the trust Brian built through his own products
- Quality over quantity — one great recommendation to a warm audience beats 100 cold emails

See `references/funnel-context.md` for the full business model documentation.

## Vendor Vetting Criteria

**PROMOTE candidates (score 3+):**
- Product price $37+ (serious product, better commission)
- Commission 50%+
- Vendor has 3+ past successful launches
- Positive reviews from other affiliates
- Product category aligns with Brian's audience (AI tools, automation, business software, health/wellness)

**REVIEW candidates (score 1-2):**
- Lower price point ($17-27)
- Unknown vendor (no track record)
- New category for Brian's audience
- Flag for Brian to decide

**SKIP candidates (score 0):**
- PLR content resellers with no original value
- Known scammy vendor patterns
- Price below $11
- Irrelevant niche

## Bonus Package Strategy

When Brian promotes a product, buyers through HIS affiliate link get bonus content. This is the differentiator.

### Bonus types Brian can offer:
- **Training video** — how to use the product for maximum results
- **Template pack** — done-for-you templates related to the product's niche
- **Case study** — Brian's personal results using the product
- **One-on-one session** — quick coaching call for buyers
- **PLR bundle** — related content they can repurpose
- **Checklist / cheat sheet** — quick-start guide

### Bonus creation workflow:
1. For each promoted launch, create a unique bonus package
2. Bonus is delivered via a landing page or email after purchase confirmation
3. Track which bonuses convert best (A/B test over time)

### Bonus page structure:
- Headline: "Get [Product] + Exclusive Bonus Pack (Worth $XXX)"
- List each bonus item with value
- Testimonials if available
- CTA: "Buy [Product] Through My Link to Get the Bonuses"

## JV Freebie / List Leverage — Bonus Provider Model (Sep 2026)

Brian can INVERT the affiliate relationship: instead of promoting others' launches, he becomes the BONUS PROVIDER — he builds a unique AI product affiliates WANT to attach to their FE/OTO offers, and captures the buyer's name on opt-in. This is list leverage: use their list to build Brian's own.

Core capture mechanic (the whole point, non-negotiable): the bonus is delivered via a registration page — "enter email + purchase receipt number to unlock." That's how a BUYER name lands on Brian's list (double opt-in on his ESP). No receipt number, no name. If the affiliate hosts the form, the play is dead.

Intent tiers (same product, three weights — have an answer for every affiliate and every funnel spot):
- Free lead magnet = thin slice (e.g. "20 AI Follow-Up Swipes"). Many names, low intent, top-of-funnel.
- FE bonus = the full system. Makes the affiliate's front-end convert better.
- OTO bonus = the crown jewel. Highest-intent buyer (just bought an upsell) = the jackpot list.

"So hot they ask" — affiliates chase YOU instead of you pitching them, only when ALL THREE hold:
1. Your product visibly makes THEIR offer convert better (more buyers / higher OTO take).
2. Zero fulfillment burden on them (self-serve delivery via your opt-in page).
3. Can't be replicated from a $7 PLR bundle.

Product positioning: sell a MACHINE, not a PDF/course. "Your AI Employee" (working prompts + SOP + done-for-you templates + walkthrough video of Brian's REAL agents doing the job) beats "another AI training course" — people pay for employees and pirate courses. Brian's moat = he runs a real agent fleet; nobody else in MLM/affiliate space can say that. Frame it as "hiring a 24/7 AI," never as training/info.

See `references/jv-freebie-list-leverage.md` for the full framework: affiliate compensation, lead ownership, audience split, don't-buy-lists warning, product candidates.

## Content Creation for Affiliate Launches

Once a launch passes vetting and Brian approves:

1. **Blog post** — Product review / "Should you buy?" / Step-by-step walkthrough
2. **Social media teasers** — 3-5 posts across platforms leading up to launch date
3. **Video script** — 3-10 min review or tutorial (YouTube, Rumble)

All content includes:
- Affiliate link
- Bonus package offer
- Honest pros/cons (authenticity matters — no hype)
- "Buyer's remorse prevention" angle — help the reader decide, don't hard sell

### Content timing (per launch):
- T-7 days: Announcement teaser ("Coming soon — review incoming")
- T-3 days: Early access / preview content
- Launch day: Full review + bonus offer
- T+3 days: Follow-up / results post
- T+7 days: Case study or deep-dive

## MunchEye Agent (Hermes Profile)

The MunchEye Monitor agent (`muncheye` profile) runs this pipeline autonomously during the deepnight shift:
- **Profile:** `~/.hermes/profiles/muncheye/` with SOUL.md
- **Night shift:** 2am scan → 3am vet → 4am write briefs → 5am handoff
- **8am dream:** Introspection + coordination with Blog Specialist
- **Status check-in:** `status_muncheye.py` → `altair.agent_daily_status`
- **Coordination:** Writes promotion briefs to `altair.agent_dreams`. Blog Specialist reads them at 4am.
- **Question engine:** Flags knowledge gaps to `altair.question_engine` (target: gemini/brian).

### Handoff to Blog Specialist
MunchEye writes Tier A/B promotion briefs at 4am. Blog Specialist reads these during their 4am content draft shift. Briefs include: product name, price, commission, launch date, content angle, bonus package, competitive intel.

### Deep Scrape Alternative
For a full data dump (all MunchEye pages, evergreens, product details):
```bash
python3 scripts/deep_muncheye_scrape.py
```
This fetches pages 1-5 of the calendar + evergreens page, parses all entries. As of Jun 15, 2026: 615 launches, 92 vendors, 104 evergreen products.

1. Fetches https://muncheye.com/ with a desktop User-Agent
2. Strips HTML entities (&nbsp;, &hellip;, &amp;)
3. Parses entries by regex: date + month + vendor + product + price + commission
4. Outputs structured JSON with: vendor, product, price, commission, raw text, vet score

### Regex pattern (Python):
```python
month_pat = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
pattern = rf'(\d+\s+{month_pat}.{{10,200}}?\.)'
```

### Known vendors to watch (updated periodically):
| Vendor | Recent Products | Track Record | Auto-Promote |
|--------|----------------|--------------|-------------|
| Abhi Dwivedi | BrowseAgent ($37), ContentReelAI ($67), Ai VidioZ ($15) | Multiple launches, 50% comm | ✅ |
| Chad Nicely | (works with Abhi Dwivedi) | Trusted partnership | ✅ |
| Todd Gross | New AI Launch ($37) | Consistent WarriorPlus vendor | ✅ |
| Paul Ponna | (trusted vendor) | Reliable launches | ✅ |
| Karthik Ramani | Marketpresso AI ($37), Adpreso AI ($47) | Consistent vendor | ✅ |
| Neil Napier | AICloser ($37), Traffic Machine | Known WP vendor | ✅ |
| Cyril Gupta | Thumble ($47) | Established vendor | ❌ (review) |
| Venkatesh et al | GrokBots 2.0, ChatBees 2.0, Devio 2.0 | Regular launches | ❌ (review) |

### Auto-Promote Logic (in code)

The `launch_intel.py` vet_launch() function auto-boosts trusted vendors:

```python
TRUSTED_VENDORS = [
    "Abhi Dwivedi", "Chad Nicely", "Todd Gross", "Paul Ponna",
    "Karthik Ramani", "Neil Napier",
]

# Auto-promote: +3 score if vendor name matches any trusted vendor
vendor_name = launch.get("vendor", "")
for trusted in TRUSTED_VENDORS:
    if trusted.lower() in vendor_name.lower():
        score += 3
```

This ensures trusted vendors always appear in the "promote" category even if their product price is low.

**Note:** Chad Nicely was added to the vendor watchlist after confirmed collaboration with Abhi Dwivedi on the June 15, 2026 MunchEye scraper run.

### Brian's Schedule (affects content timing)
- **Crew2 starts June 29** — 80-hour weeks (Crew2 + Idemia)
- **Mon-Fri 8am-4:30pm = autonomous window** — never contact Brian during these hours
- Content creation, bonus packages, launch research happens during autonomous window
- Brian checks in before/after work — have briefings ready
- If a launch goes live during autonomous hours, content gets queued for Brian's evening review

## Known Vendors Registry

Track vendor reputation over time. File: `references/known-vendors.md`

Entries include:
- Vendor name
- Products launched
- Commission rates offered
- Quality assessment (based on product reviews, affiliate feedback)
- Launch punctuality (did they deliver on time?)
- Past relationship with Brian (any history?)

## Bad Actor Detection — Auto-Blacklist Signals

Morpheus runs these detection rules against every vendor. Evidence-linked. Automatic.

### 🚩 PLR REBRAND DETECTION
Same product, new name, new graphics. Zero innovation.
- **Detection:** Morpheus compares product descriptions, feature lists, and screenshots across launches
- **Signal:** >80% feature similarity to a prior launch by a DIFFERENT vendor = PLR rebrand
- **Action:** BLACKLIST. Never promote PLR rebrands.

### 🚩 FAKE SCARCITY
"Only 100 copies!" — but relaunches every month. "Cart closes Friday!" — but opens again Monday.
- **Detection:** Track launch count with "cart close" dates vs actual close dates. >3 relaunches of same product = pattern
- **Action:** WATCHLIST. Promote only if product quality is independently verified.

### 🚩 INFLATED PRICING
"$997 value! Today only: $47!" — but never actually sold at $997. FTC violation.
- **Detection:** Wayback Machine CDX API check. Was the product EVER listed at the claimed "original" price?
- **Action:** BLACKLIST if never listed at claimed price. Misleading pricing = reputation damage.

### 🚩 HIGH REFUND RATES
- **Detection:** WarriorPlus/JVZoo vendor pages sometimes show refund rate. >15% = bad.
- **Signal:** Also: affiliate forum complaints about chargebacks, "vendor not paying commissions" threads
- **Action:** BLACKLIST if >15% refund rate AND affiliate non-payment complaints exist.

### 🚩 SHADY AFFILIATE TERMS
- **Detection:** Scrape JV page / affiliate terms page. Flag risky clauses:
  - "We reserve the right to not pay commissions"
  - "Minimum $100 threshold" (designed to never be reached)
  - "Commissions paid net-60" (delayed, easy to not pay)
  - Commission reservation (vendor can cancel your commissions for any reason)
- **Action:** WATCHLIST with warning. Flag to Brian before promoting.

### 🚩 STOLEN/FALSE TESTIMONIALS
- **Detection:** Reverse image search testimonial headshots. If same photo appears on 5+ product pages by 5 different vendors = stock photo. Real testimonials have real names + real businesses.
- **Action:** BLACKLIST if testimonials are verifiably fake.

## Competitor Affiliate Intelligence System

For every launch we consider promoting, Morpheus maps the competitive landscape.

### WHO ARE THEY?
- Google: "[product name] review" → top 20 results
- Google: "[product name] bonus" → top 20 results  
- YouTube: "[product name] review" → top 10 videos
- X/Twitter: "[product name]" → who's tweeting
- Facebook Groups: search product name → who's posting

### WHAT WE TRACK (per competitor)
- Name, website URL, YouTube channel, social handles
- Content strategy (review? tutorial? comparison? unboxing?)
- Bonus offer details (what are they giving away?)
- Landing page structure (template type, hooks, CTAs)
- Email capture method (ConvertKit, MailerLite, custom?)
- Publishing cadence (launches/week, content volume)
- List size proxy (YouTube subs, Twitter followers, website traffic estimate)
- Affiliate link patterns (Pretty Links? direct? own redirect?)
- Distribution channels (blog, YouTube, email, social, Telegram)

### MORPHEUS ANALYSIS
1. **Content quality assessment** — "Competitor A: 4,200 word review. 14 screenshots. Video embedded. Our gap: need 5,000+ to beat."
2. **Bonus strategy reverse-engineering** — "Competitors offer PLR packs. Our edge: personal setup video + case study."
3. **Distribution gap map** — "No competitor has Telegram. No competitor publishes on Rumble. Only 2 of 14 do video."
4. **Traffic source analysis** — "They rank by writing comparison posts that attract backlinks from other affiliates."
5. **JV potential scoring** — "Competitor D: has JV'd with 6 others. Solo operator. JV-friendly."

### AUDIENCE ACQUISITION TARGETS
Morpheus identifies how to ethically siphon their audience:
- **Out-content them:** Publish better reviews on same products → outrank on Google → their traffic becomes ours
- **Better bonuses:** Design superior bonus packages → other affiliates link to us instead
- **YouTube algorithm:** Publish better videos on same products → "viewers also watched" cross-pollination
- **Community presence:** Find their audience hangouts (Telegram, FB groups, WarriorForum) → provide genuine value → organic discovery
- **JV outreach:** Identify JV-friendly competitors → propose collaboration

## Launch Jacking Automation Engine

Once a launch is scored PROMOTE, the automation fires.

### LANDING PAGE GENERATOR
- 5 HTML templates: Review page, Bonus page, Comparison page, Tutorial page, Bridge page
- Auto-populated from JV page data: headline, product image, features, price, affiliate link, countdown timer, bonus section, FAQ
- Deploy to Cloudflare Pages via API (free, fast, custom domain)
- Email capture form on every page → PostgreSQL subscribers table
- A/B testing: headline variants, bonus structures, CTA placement

### EMAIL SEQUENCE ENGINE
- 6-email timed drip per launch:
  - T-5: "Something big is coming..." (teaser)
  - T-3: "Here's what I found about [Product]" (preview/review)
  - T-1: "Launching tomorrow — bonus details revealed" (anticipation)
  - T-0: "IT'S LIVE — my link + bonus instructions" (launch day)
  - T+1: "Cart closing soon + OTO breakdown" (urgency)
  - T+3: "Final call" (last chance)
- Swipes from JV page, rewritten in Brian's authentic voice (NOT copy-paste)
- Amazon SES sending via boto3 (62K emails/month free)
- Personalization: name, product interest, past purchases
- Open/click tracking per email

### AFFILIATE LINK TRACKER
- Own redirect server: click.ourdomain.com/offer123
- Logs: timestamp, IP, user agent, referrer, subscriber ID
- Conversion tracking via pixel or postback from affiliate network
- Dashboard: clicks, conversions, EPC, revenue per link/launch

### BONUS DELIVERY SYSTEM
- Auto-detect buyer (email match or click-tracking cookie)
- Send bonus links immediately after purchase confirmation
- Tiered bonuses: front-end buyer gets base bonus, OTO buyer gets premium bonus
- Track which bonuses drive most conversions (A/B test)

### REVENUE DASHBOARD
Per-launch metrics: clicks, sales, conversion rate, EPC, total revenue, ROI
Historical: vendor performance, product category trends, list growth correlation

## Evergreen Content Planning Engine

For products that sell continuously (not launch-dependent).

### SEO GAP ANALYSIS (Morpheus-driven)
- Identify competitor articles ranking for buyer-intent keywords
- Analyze: word count, structure, freshness, backlinks, multimedia
- Score difficulty: "Can we beat this in 6-12 weeks?"
- Output: prioritized keyword list with estimated traffic and conversion projections

### KEYWORD OPPORTUNITIES
- Long-tail: "[product] alternative for beginners" (underserved)
- Comparison: "[Product A] vs [Product B]" (high buyer intent)
- Bonus: "[product] bonus package" (direct purchase intent)
- Tutorial: "how to use [product] for [niche]" (top of funnel)

### CONTENT DECAY DETECTION
- Track review freshness: when were top-ranking reviews last updated?
- Product updates: has the product changed since reviews were written?
- Window: "Top 3 reviews are 14-18 months old. Product updated 3 times since. Opportunity."
- Estimated: publish updated review → capture rankings in 6-8 weeks

### CROSS-NICHE OPPORTUNITY MAPPING
- "Network marketers need video tools → ContentReelAI review"
- "Real estate agents need CRM → Marketpresso review"
- "Health coaches need scheduling → [find calendar tool in launches]"
- Morpheus maps product features to audience needs across niches

## Revenue Targets

| Phase | Source | Assumptions | Monthly |
|-------|--------|------------|---------|
| Phase 1 | Launch jacking | 500-person list, 2 launches/week, 8% conversion | $560 |
| Phase 2 | Launch jacking | 2,000-person list, 2 launches/week, 8% conversion | $2,256 |
| Phase 3 | Evergreen SEO | 10 review pages ranking top 5, 500 visits/mo each | $7,400 |
| Combined | Launches + Evergreen | Phases 2 + 3 together | ~$9,656/mo |

**Per-launch math (conservative, 500 list):**
- 500 subscribers × 35% open rate = 175 see offer
- 175 × 15% click rate = 26 click affiliate link
- 26 × 8% conversion = 2 sales
- Front-end: $37 × 50% = $18.50 × 2 = $37.00
- OTO take: 1 of 2 takes $67 OTO × 50% = $33.50
- **Total per launch: ~$70.50**

**Per-launch math (2,000 list):**
- 2,000 × 35% = 700 open → 105 click → 8 sales
- $148 front-end + $134 OTOs = **~$282/launch**

## Penny + Morpheus Integration

### PENNY (Qwen 2.5 7B, CPU inference) — Fast Extraction
Takes raw scraped data and extracts structured fields:
- MunchEye → vendor, product, price, commission, date, niche
- JV pages → swipes, banners, OTO map, commissions, calendar
- Competitor pages → name, strategy, bonuses, traffic indicators
- Vendor profiles → history, ratings, refund rates

### MORPHEUS (Qwen 2.5 14B, CPU inference) — Intelligence Discovery
Takes Penny's structured data and discovers patterns:
- Vendor clusters, niche momentum, pricing trends
- Content gaps, competitor mapping, audience acquisition targets
- Bad actor detection (all signals above)
- Launch decision scoring (0-100 with evidence)

### MORPHEUS FEEDBACK LOOP
Morpheus generates NEW search queries based on discoveries:
- "Abhi Dwivedi" Chad Nicely partnership JV history
- site:muncheye.com "[vendor name]" past launches
- "[product category]" alternative OR competitor review
- "[vendor name]" refund OR complaint OR "not paying"
- These queries feed into the Custom Search Engine → new data → Penny extracts → Morpheus discovers more → loop compounds

### Integration with Custom Search Engine + Free Intel Sources
The affiliate pipeline pulls from the unified intelligence fabric. All free sources (SEC EDGAR, Wayback Machine, FB Ads Library, Reddit, RSS, etc.) feed the search engine. The search engine deduplicates and routes relevant intel to the affiliate pipeline. No source is siloed — vendor financials, competitor movements, and market trends all inform launch decisions.

Launches that pass vetting become content topics. The content-funnel skill handles:
- Which platform gets which content (blog vs video vs social)
- The Medium → Substack → blog pipeline
- Multi-lead-time content sequencing
- Platform-specific formatting

This skill handles:
- WHAT to promote (the discovery and vetting)
- WHY to promote it (the vetting criteria)
- WHAT bonus to offer (the differentiation)

Both skills together: discover → vet → create content → promote → track.

## Pitfalls

- **Don't promote based only on commission %** — a $67 product at 50% ($33.50/sale) beats a $17 product at 100% ($17/sale). Calculate expected EPC, not just commission rate.
- **Don't skip vendor vetting** — promoting one scam product burns your list. One bad recommendation and subscribers unsubscribe. Trust is the entire asset.
- **Don't over-promote** — max 1-2 launches per week. Content quality over quantity. Your audience isn't an ATM.
- **Don't forget bonus delivery** — if you promise bonuses, have an automated system to deliver them. Manual delivery doesn't scale and damages trust when it fails.
- **Native ads rule** — always disclose affiliate links (FTC compliance).
- **Don't copy-paste JV swipes** — vendor-provided emails are generic. Rewrite in Brian's authentic voice with his personal experience using the product. Copy-paste swipes = same email as 500 other affiliates = ignored.
- **One bad vendor blacklisted is better than ten good launches promoted** — reputation compounds. Every promotion is a vote of confidence. Protect the list.
- **Speed wins launch jacking** — the first good review gets the most traffic. Launch day content must be queued BEFORE launch. If you're writing on launch day, you're already late.
- **Evergreen beats launch jacking long-term** — one SEO-optimized review ranking #3 generates commissions for YEARS. Launch jacking is the sprint; evergreen is the marathon. Do both.
- **Host launch-jacking + evergreen on the SAME domain, one niche — never split them.** Launch jacking is a speed game: you get ~2 weeks to rank a launch post, and domain authority (which evergreen guides earn via backlinks) is what ranks you inside that window. A pure launch-jacking domain also gets caught by Google's Helpful Content / site-reputation updates; genuine evergreen content is what lets the domain survive them. Keep it ONE coherent niche (affiliate/launch/funnel marketing) — don't bolt on unrelated topics. Structure: launch posts under /reviews/ or /launches/, evergreen authority under /learn/ or /guides/.
- **JV page data is the blueprint** — the vendor hands us everything. Our job is extract, personalize, deploy. Don't rebuild from scratch what they already provided.
- **Don't promote PLR as original** — if you discover a launch is a PLR rebrand (Morpheus similarity >80%), blacklist it even if the commission looks good. PLR = zero differentiation = race to the bottom.
- **Don't promote a product Brian wouldn't use** — authenticity is the only moat. If Brian wouldn't buy it, don't sell it.

## Verification

After each daily run, verify:
1. MunchEye returned results (not blocked)
2. JSON output file was created
3. At least one product was scored as "promote" or "review"
4. No duplicate entries from previous day

## Cron Jobs\n\n| Job | Schedule | Script |\n|-----|----------|--------|\n| Daily launch intel | 0 6 * * 1-5 | `scripts/launch_intel.py` (job f5a70a01bf8a) |\n