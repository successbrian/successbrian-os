---
name: agent-provisioning
description: "Bootstrapping new autonomous Hermes agents on the ecosystem — create profile, set identity, wire up DB/A2A/hub, schedule cron cycles, copy domain skills, register on A2A hub, create campaign records. Repeatable pattern for deploying multi-city lead scouts."
version: 1.5.0
author: Altair / SuccessBrianOS
---

# Agent Provisioning — Bootstrapping New Autonomous Agents

Create a new Hermes agent profile from scratch and hook it into the ecosystem (DB, A2A hub, SearXNG, cron, domain skills).

## Architectural Policy (Established June 15, 2026)

### Build Agents on Alpha — Use Gamma for Compute

This is the new direction for all agent development:

| Machine | Role | Hardware |
|---------|------|----------|
| **Alpha** (K11-Alpha) | Agent HUB — build, train data, library, orchestration | Ryzen 9, 90GB RAM |
| **Gamma** | Heavy COMPUTE — model training, parallel workers, big inference | AMD Epyc, 128GB RAM, 64 cores |

**Rules:**
- ALL new agent development happens on Alpha. Profiles, skills, configs, training data.
- Gamma is for EXECUTION — once an agent is built here, deploy a gateway there.
- Gamma's 16 old agents + sub-agents need to be replaced. Extract valuable ones (blogging specialist), duplicate on Alpha, then tear down old Gamma agents.
- Gamma runs the heavy workloads: trains models in hours instead of days, runs deep research pipeline, handles parallel scout execution.

### Multi-Business Template

The funnel architecture is a template copied for every business, not just Oliabo:
- **Oliabo** (current — June/July focus)
- **Got Backup** (next)
- **Neumi** (after)
- **LifeWise.biz** (after)
- Future businesses

Each gets per-business scout brains + content creator voices. Infrastructure stays shared.

## When to Use

- Deploying a new regional lead scout (oliabo-duluth, oliabo-mankato, etc.)
- Reviving a dormant agent whose cron/gateway/A2A registration has rotted
- Adding any autonomous agent that needs to discover, report, and communicate via A2A
- NOT for temporary agent instances — use `delegate_task` for one-off subagents

## Pre-Flight Check: Is This Region Worth It?

Brian's rule: **If a region can't produce 25,000 contactable leads, don't bother running a scout there.** The funnel is too narrow to generate meaningful attendance.

Before provisioning, assess:
- Population of the metro area + 100mi radius
- Lead density (gyms, wellness centers, churches, MLM presence, business density)
- If the math doesn't support 25K, skip it — or flag it as exploratory-only

Exploratory scouts (cities that might not hit 25K) are fine if Brian explicitly requests them, but don't deploy unasked.

## Provisioning Checklist

### 1. Create Profile Directory

```bash
# REQUIRED: Use the Hermes CLI to create the profile. This sets up config.yaml,
# SOUL.md, skills directory, and registers the profile for cron scheduling.
# Using mkdir alone will leave the profile unrecognized by the Hermes scheduler.
hermes profile create <agent-name>

# Then add custom identity files:
mkdir -p ~/.hermes/profiles/<agent-name>/{scripts,logs,memory}
```

> ⚠️ Cross-profile guard: When creating/modifying a profile other than your own, you may need `cross_profile=True` on write_file/patch calls. Use this ONLY when the user explicitly directs you to create another profile.

### 2. Identity Files

**SOUL.md** — The agent's identity and mission:
```markdown
# SOUL — [Agent Display Name]

## Mission
[One-line: what this agent does]

## Territory
[Geographic scope — e.g. "Duluth, MN metro area + 100mi radius"]

## Core Truths
- You discover, you don't invite. Find them, tag them, hand them off.
- Real names, real people. Never fabricate.
- Geotag everything — city/zip minimum.
- Report upstream. Silence = blocked.
```

**IDENTITY.md** — Machine-readable identity:
```markdown
Name: [Display Name]
Profile: [profile-dir-name]
Type: Hermes agent (autonomous)
Mission: [One-line mission]
Reports: meghan-alpha via A2A hub
Database: lead_scraper.oliabo_leads
```

**TOOLS.md** — Ecosystem wiring (use localhost, NOT the external IP):
```markdown
## SearXNG
URL: http://100.118.196.66:8888
Search: GET /search?q=<query>&format=json

## PostgreSQL
Host: 127.0.0.1 (NOT 100.118.53.47 — pg_hba.conf restriction)
Port: 5432
Database: ecosystem_central
User: memory_writer
Table: lead_scraper.oliabo_leads

## A2A Hub
URL: http://100.118.196.66:18087
Agent ID: <agent-name>
```

### 3. Config & Skills

```bash
# Config from canonical template
cp ~/.hermes/profiles/oliabo-chicago/config.yaml ~/.hermes/profiles/<agent-name>/config.yaml

# Prospecting skills from edina (for lead scouts)
cp -r ~/.hermes/profiles/oliabo-edina/skills/prospecting \
      ~/.hermes/profiles/<agent-name>/skills/prospecting/
```

### 4. Cron Jobs

Create `cron/jobs.json`. Two standard jobs for a lead scout:

**Search Cycle** (every 4 hours for standard scouts; every 15 min for aggressive agents like dead-mlm):
```json
{
  "id": "<ts>-<agent>-search",
  "name": "<agent>-search-cycle",
  "prompt": "Run the [City] search cycle. Find people in the [City] metro area who would attend an Oliabo event. Search for: health and wellness enthusiasts, current or former network marketers, people following Oliabo on social media, local business owners (gyms, yoga studios, health food stores), MLM-curious professionals. Use SearXNG, local business directories, chamber of commerce listings, event attendee lists. Store leads in lead_scraper.oliabo_leads table (city='[city-slug]'). Report new prospects to meghan-alpha via A2A hub.",
  "skills": ["lead-finding-free-sources", "social-vetting-free-tools"],
  "schedule": {"kind": "cron", "expr": "0 */4 * * *"},
  "enabled": true,
  "deliver": "local"
}
```

**A2A Poll** (every 30 min for standard; every 15 min for aggressive agents):
```json
{
  "id": "<ts>-<agent>-a2a",
  "name": "<agent>-a2a-poll",
  "prompt": "Poll the A2A hub at http://100.118.196.66:18087 for pending directives addressed to [agent-id]. Process directives from meghan-alpha. Send heartbeat via agents/heartbeat. Report back via message/send.",
  "skills": ["a2a-protocol"],
  "schedule": {"kind": "cron", "expr": "*/30 * * * *"},
  "enabled": true,
  "deliver": "local"
}
```

Use a millisecond timestamp for the job ID (Python: `int(time.time() * 1000)`).

### 5. Register on A2A Hub

```python
import json, urllib.request, time

HUB = "http://100.118.196.66:18087"
body = {"jsonrpc":"2.0","method":"agents/register","id":int(time.time()*1000),
        "params":{"agentId":"<agent-id>","displayName":"<display>","description":"<desc>"}}
req = urllib.request.Request(HUB, data=json.dumps(body).encode(),
    headers={"Content-Type":"application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=10) as resp:
    print(json.loads(resp.read().decode()))
```

Expected: `{"result": {"registered": "<agent-id>", "heartbeat_ttl": 120}}`

### 6. Notify Peer Agents via A2A

```python
body = {"jsonrpc":"2.0","method":"message/send","id":int(time.time()*1000),
        "params":{"to":"oliabo-edina","from":"altair",
                  "payload":{"message":"New scout deployed: <agent-id>"},
                  "msg_type":"report"}}
```

### 7. Parallel Deployment

When provisioning 3+ scouts, use `delegate_task` with parallel tasks:

```python
delegate_task(tasks=[
    {"goal": "Create oliabo-duluth profile...", "toolsets": ["terminal", "file"]},
    {"goal": "Create oliabo-mankato profile...", "toolsets": ["terminal", "file"]},
    {"goal": "Create oliabo-rochester profile...", "toolsets": ["terminal", "file"]},
])
```

Register on the hub and notify peers in the parent session after all profiles complete.

## Target Table

All Oliabo lead scouts write to a single unified table:

| Property | Value |
|----------|-------|
| Database | `ecosystem_central` (NOT `leads_db`) |
| Schema | `lead_scraper` |
| Table | `oliabo_leads` |
| Campaign tag | `city` column (e.g., `city='duluth'`) |
| Connection | `127.0.0.1:5432`, user `memory_writer` |
| Permissions | `memory_writer` has INSERT |

The `gamma_data` schema in `leads_db` is owned by `gamma_fleet` — `memory_writer` has zero permissions there. Not the scout table.

## Reviving a Dormant Agent

When an existing agent (like dead-mlm) has rotted and needs to be brought back online:

### 1. Audit the Profile

Check for broken references in cron jobs:
```bash
cat ~/.hermes/profiles/<agent-name>/cron/jobs.json
# Check if referenced skills actually exist
find ~/.hermes/profiles/<agent-name>/skills -name "SKILL.md"
```

Common rot: skill references that don't exist (e.g., a "scout" skill that was never created), stale DB table names, outdated schedule intervals.

### 2. Fix Skill References

Update `cron/jobs.json` to reference real, existing skills in the profile. For lead scouts, the prospecting skills are:
- `lead-finding-free-sources`
- `social-vetting-free-tools`
- `a2a-protocol`

If the skills don't exist in the profile, copy them from a working profile:
```bash
cp -r ~/.hermes/profiles/oliabo-edina/skills/prospecting ~/.hermes/profiles/<agent-name>/skills/prospecting/
```

### 3. Set Aggressive Cycles if Needed

Brian's directive for high-priority agents: "15-minute heartbeats, get moving yesterday."

Standard search cycle: `0 */4 * * *` (every 4 hours)
Aggressive search cycle: `*/15 * * * *` (every 15 minutes)
Standard A2A poll: `*/30 * * * *` (every 30 minutes)
Aggressive A2A poll: `*/15 * * * *` (every 15 minutes)

### Multi-Pass Research Chains (context_from)

For deep research where one pass isn't enough (e.g. finding the perfect blog launch article), chain multiple cron jobs that build on each other:

```json
{
  "id": "pass-1-initial",
  "schedule": "once at 2026-06-13 07:00",
  "prompt": "First pass: brainstorm 20 angles, broad keyword research...",
  "deliver": "local"
},
{
  "id": "pass-2-rehash",
  "context_from": ["pass-1-initial"],
  "schedule": "once at 2026-06-13 09:00",
  "prompt": "RE-HASH: Read the previous output, challenge every angle, tighten the list...",
  "deliver": "local"
}
```

Each job reads the most recent completed output of the previous one. The pattern:

- **Chained via `context_from` array** — pass the previous job's ID
- **Same `deliver: local`** — each pass saves its own file
- **One-shot schedules** — no recurring jobs
- **Final pass compiles everything** — Brian only sees the final report
- **Never contact anyone** — these are research-only chains

Real example: Got Backup blog launch used 9 passes over 19 hours (7am → 2am) to refine 20 article angles down to 1 winner. See `~/.hermes/profiles/altair/cron/jobs.json` for the full chain with job IDs starting with `gbuf-`.

The cron jobs only fire when the profile has a running gateway. If there's no service/process for this profile:

**Launch pattern:**
```bash
HERMES_PROFILE=<profile-name> \\
  /home/successbrian/.hermes/hermes-agent/venv/bin/python \\
  -m hermes_cli.main gateway run --replace
```

**Verify:**
```bash
cat /proc/<pid>/environ 2>/dev/null | tr '\\0' '\\n' | grep HERMES_PROFILE
```

## Script-Only Cron Jobs (no_agent: true)

For pure Python/Bash scripts that don't need LLM reasoning, set `no_agent: true` on the cron job. This:
- Skips the LLM entirely (no model/provider required)
- Runs the script directly on schedule
- Delivers stdout verbatim as the message (or silent if empty)

**Example for script-only deal desk cycle:**
```json
{
  "script": "python3 cycle_4hour.py",
  "workdir": "/home/dealsdesk",
  "no_agent": true,
  "deliver": "local"
}
```

The script must handle all logic (database queries, A2A calls, logging) itself. Include database credentials inline or in the script, as `.env` sourcing may not work in the cron subprocess.

The gateway has no messaging platforms by default (just cron). That's fine — it only needs to fire the profile's cron jobs and A2A heartbeats.

### 5. Verify A2A Registration

```python
r = a2a_call("agents/register", {
    "agentId": "<agent-id>",
    "displayName": "...",
    "description": "..."
})
# Then heartbeat to mark active
r2 = a2a_call("agents/heartbeat", {"agentId": "<agent-id>", "status": "active"})
```

### Blogging Specialist (Gamma Agent — Needs Migration)

A pre-existing agent on Gamma that handles blog content strategy. Current status:
- Gamma is offline (100.93.63.98, unreliable node)
- Once back online: extract conversation history → train content creator models on Alpha
- Duplicate the agent setup here, then tear down the Gamma version
- Part of the 16-agent Gamma restructuring

### Web Page Specialist (New Agent Type — Identified June 15, 2026)

Builds and maintains event landing pages with RSVP functionality. Not a one-time build — ongoing as events change.

**Responsibilities:**
- Build event landing pages (RSVP forms, event details, dates/times)
- Handle RSVP workflow (form submission → confirmation → attendance tracking)
- Maintain across multiple events
- Wire RSVP data back to lead tracking (which scout source, which event, who showed)

**When to create:** Events need landing pages with RSVP functionality, and manually building each one isn't scalable.

**Key differences:**
- OUTPUT is web pages, not leads
- Needs hosting/deployment knowledge
- RSVP data feeds back into the lead pipeline
- Ongoing maintenance, not campaign-based

## Agent Types (beyond Standard Scouts)

### Product Reseller Agent — Know, Prospect, Sell

For agents that represent a specific product Brian can resell (Got Backup, MemoryPlace, etc.). Differs from lead scouts: targets market segments, not geographic regions. Identity is sales/marketing, not data collection. Dual purpose: direct sales + lead gen for other funnels.

**When to create one:** Brian says "we need a [product] agent" — research the product first, then provision.

**Pre-provisioning: Research the product. Don't ask Brian what it is.**
1. Find the parent ecosystem domain (e.g., gotbackup.com, memoryplace.com)
2. Search parent domain for product mentions: `curl + sed strip tags + grep`
3. Probe standalone domains: `product.com, product.io, productname.parentdomain.com`
4. Extract: one-sentence what-it-does, pricing, features, use cases, company/team
5. Save condensed intel as a reference file: `references/<product>-product-intel.md`
6. Present findings to Brian for confirmation before building the agent

**Provisioning checklist:**

1. **Create profile:**
   ```bash
   mkdir -p ~/.hermes/profiles/<product>/{scripts,logs,memory}
   ```

2. **AGENTS.md** — Agent identity + mission:
   - What the product is in one sentence
   - The RESELLER play (Brian has access via GBU Pro or direct)
   - Target verticals (market segments, not cities — e.g., "dance competitions, wedding venues, church events")
   - Pitch angle (the single best opening line)
   - How to find prospects (Eventbrite, Google Maps, Facebook, specific directories)
   - Competitive landscape
   - Key contacts (altair, meghan-alpha)

3. **SOUL.md** — The agent's personality:
   - Enthusiastic about the product's specific value
   - Direct, sales-focused
   - Prospecting-first mentality

4. **Scout script** (`scripts/<product>_scout.py`):
   - Web-research-based (DB access may be restricted from Alpha)
   - Searches for prospects by vertical (Eventbrite, Google business search, directories)
   - Can be enhanced with DB queries if access is available

5. **Initial cron job** (one-shot, morning after creation):
   - Loads the profile
   - Studies the product site
   - Runs the scout
   - Reports prospects found

6. **Key difference from standard agents:** Product reseller agents typically DON'T need:
   - A2A hub registration (unless they grow to need inter-agent chat)
   - A persistent gateway daemon (cron-based is sufficient — multiple one-shot cron jobs can chain via `context_from`)
   - DB write access (they're prospecting, not collecting)
   - Geographic targeting (they target market verticals)

They DO need:
   - Deep product knowledge (study the site, FAQ, pricing) — research independently BEFORE asking Brian what it is
   - Sales copywriting instinct
   - Vertical-specific research tactics
   - Content generation: blog ideas, social media teases, meme concepts, carousel posts
   - **Monthly photo event strategy** (for photo-capture products like MemoryPlace) — dogfood the product monthly by posting a QR code on social media, having followers upload photos, curating highlights, and inviting everyone to view the gallery. Zero-pitch sell: participants experience the product firsthand. Agent suggests themes, drafts post copy, tracks engagement, and identifies conversion opportunities after 3 months.
   - **Cross-product ecosystem positioning** — for agents targeting real estate agents or other high-value verticals, know the full stack and position accordingly. Brian's real estate stack:
     1. Vibe-coded websites (custom lead gen sites)
     2. MarkoMax (social media automation)
     3. MemoryPlace (open house QR photo capture → builds email lists)
     4. Got Backup (file/contract/photo protection)
     The agent's pitch should start with whichever pain the prospect feels most, then expand. Every product is an entry point. See `references/markomax-agent-setup.md` for the real estate vertical breakdown.

### Scaling: One Product → Many Vertical Specialists

When a product has multiple distinct buyer personas, create separate agents for each vertical instead of one generalist. Each agent speaks the exact language of its audience.

**When to split:** Brian names a second or third ideal customer type for the same product. (e.g., "Systeme.io is good for coaches... and MLM... and bloggers..." → create one specialist per vertical.)

**Pattern (Systeme.io example — 9 agents for one product):**
```
systemeio-scout/              → general lead hunter across all verticals
systemeio-content/            → listens for questions, creates training content
systemeio-mlm/                → speaks downline, replicators, funnel building
systemeio-coach/              → speaks client acquisition, memberships
systemeio-bloggers/           → speaks SEO, content calendars, monetization
systemeio-newsletter/         → speaks open rates, list growth, paid subs
systemeio-course/             → speaks drip content, student management
systemeio-affiliate-marketers/→ speaks split testing, conversion tracking
systemeio-flipper/            → speaks ClickFunnels/GoHighLevel migration
```

**Each specialist's AGENTS.md is 3-4 paragraphs.** They don't need the full provisioning checklist. Just: identity (who they sell to), pitch angle (in that audience's language), and how to find them (specific to that vertical).

**How to decide:** If the product has 3+ distinct buyer types with different pain points and different language, split. If all buyers have the same pain (e.g., "I need backup"), one agent is enough.

### Ecosystem Educator Agent (SendShark Pattern)

For products where the audience is Brian's EXISTING ecosystem — no cold prospecting, only educating people already in the GBU downline about a product they have access to.

**When to create:** Brian says "people already engaged in my GBU ecosystem (not new people) — this can share with them that [product] exists and educate them on it."

**Key differences from Product Reseller Agent:**
- No prospecting. No outreach. Only existing ecosystem.
- AGENTS.md "Role" section explicitly says: "Primary audience: existing GBU ecosystem. Not for cold prospecting."
- Does NOT need scout scripts or cron pipelines (yet)
- Content-focused: how-to guides, feature explanations, competitive comparisons
- Pipeline position: exists AFTER onboarding agent — works with active users

### Audience Engagement + Content Intelligence Agent (Got Backup Zoom Pattern)

For agents that work with an EXISTING AUDIENCE (downline, customers, warm leads) to keep them engaged, identify content opportunities from real-world questions, broadcast special offers, and feed the downline.

**When to create:** Brian says "drives attendance to Zoom events... drives viewership of replays... drives blog readership... drives social engagement... keeps downline engaged."

**Core workflow (Listen → Create → Distribute):**
1. **Listen:** Scour social media (Reddit, Twitter, FB Groups, YouTube comments, Quora) for real questions people are asking about the product's domain
2. **Create:** Turn each signal into blog post + short video script + social tease using the user's exact words
3. **Distribute:** Push to engaged audience post-publication. Track opens/clicks/shares.

**Additional responsibilities:**
- **Event attendance:** Promote upcoming Zoom events to relevant segments, send reminders, follow up with replay link
- **Deal broadcasting:** Watch the product founder's social channels (IG, FB, email, X) for special offers → segment by funnel position → distribute → track conversions
- **Downline feeding:** Keep existing downline energized with replays, training, wins, talking points
- **Pipeline position:** Sits at the bottom — after prospecting agents find leads and onboarding agents activate them

**AGENTS.md structure:** See `hermes-profile-management` skill's Content Intelligence Agent Archetype section for the full template.

### User Activation / Onboarding Agent (GBU Onboarding Pattern)

For getting new signups to actually USE the product. A signup that never logs in is worthless — this agent makes sure they activate.

**When to create:** Brian says "I need an onboarding specialist for every business."

**Coverage:** One onboarding agent can cover an entire product family (e.g., "GBU Onboarding" covers Got Backup + MarkoMax + MemoryPlace + SendShark + Viduber — all under one umbrella).

**Timed lifecycle:**
- Day 0: Welcome + setup + first configuration
- Day 3: First value check — have they used it yet?
- Day 7: Training + natural cross-sell ("You're using backup — want to automate your social media too?")
- Day 14: Advanced features + community
- Day 30: Review — active users get upsell, struggling users get help, dormant users get re-engagement

**AGENTS.md structure:** See `hermes-profile-management` skill's User Activation Agent Archetype section for the full template.

**Outreach structure (when Gmail is wired up):**
   - 450 emails/day cap
   - 50 web-researched prospects (manually found via Google Maps, Eventbrite, directories)
   - Up to 400 DB-sourced prospects (from people_unified, excluding anyone in an active pipeline for another agent)
   - Lead scoring 00-99 (Relevance + Contactability + Event Frequency + Budget Signal)

**Multi-pass research chain pattern:** For deep work (blog launch, market research, product strategy), chain multiple one-shot cron jobs where each pass reads the previous one's output via `context_from`. Example: MemoryPlace used 7 passes over 3 days (Sat 7am → Mon 9pm) to go from raw research → scored prospects → monthly event plan → final compiled report. Each pass focuses on a different layer — first pass is broad research, middle passes refine and challenge, final pass compiles everything for the user.

### General Scout — Miscellaneous Loose-End Sources

For agents that need to cast a wide net across news, events, business filings, and directories:

**SOUL.md mission:**
- Collect leads from miscellaneous public sources
- If a source produces 0 leads after 3 tries, deprioritize it
- Surface accidental intel
- Report what works and what doesn't

**Source rotation (one per 15-min cycle):**
1. Local news — SearXNG for "promoted" OR "appointed" OR "new hire" with city names
2. Eventbrite — curl event pages, extract organizer names
3. Craigslist — deep-scrape resume/gig listings for contact info
4. Business filings — SearXNG for business license applications
5. Podcast guests — SearXNG for "podcast" + "interview" + city
6. Local lists — "40 under 40", "Best of", "rising star"
7. Church/school staff directories
8. Chamber of commerce new members

**Storage:** `city='general'`, `source='general_scout_<type>'`

### Audience Follower Scout (Gundry-style)

For agents that collect followers of a specific high-value account across platforms:

**Platforms to attempt (ordered by accessibility):**
1. **TikTok** — `tiktok.com/@[handle]` — full public profile data (followers, bio, video count). Uses `site:tiktok.com @handle` or direct curl.
2. **Pinterest** — `pinterest.com/[handle]` — public follower counts. Partially accessible.
3. **YouTube** — Via SearXNG: `site:youtube.com @handle` or channel search. JS-rendered but searchable.
4. **Instagram** — Requires valid session (see IG Daemon pattern). When session is expired or rate-limited, fall back to SearXNG for mentions across other sites.
5. **Reddit** — `reddit.com/user/[handle]/about.json` — full public JSON API, no login needed.

**Tagging:** Store with city='[target]' (e.g., 'gundry'), source='[target]_[platform]', notes tagged 'health_interested' or relevant category.

### Lyra Health Monitor — Agent Census

For the agent responsible for checking all A2A-registered agents' health every cycle:

**Each cycle:**
1. Call `agents/list` on the A2A hub
2. For every agent, check: status (active/offline/stale), last_heartbeat vs TTL, known host
3. Flag agents that should be running but show offline/stale
4. Report to altair and meghan-alpha with format:
   "Lyra Health Check: X agents total, Y active, Z offline/stale.
    GOOD: agent1, agent2...
    PROBLEMS: agent4 (offline since HH:MM), agent5 (stale...)"

**Heuristics:**
- Agents that should always be running: altair, vera, lyra, dead-mlm, instagram-scraper, gundry-followers
- Offline agents that are expected to be offline (like oliabo-chicago with no running gateway) are informational, not alerts
- 15-min cycles

### Closing Agent (Pipeline-End Meeting Driver)

For agents that sit at the end of the sales pipeline and drive Zoom/meeting-based closing. Takes leads generated by upstream agents (MemoryPlace, MarkoMax, Got Backup) and converts them.

**When to create one:** Brian says "we need a [product]-zoom agent that drives the meetings" or "an agent that closes deals."

**Mission:** Book, run, and follow up on meetings. Never cold-prospect — that's the upstream agents' job.

**Provisioning checklist:**

1. **Profile** — standard directory layout (AGENTS.md, SOUL.md, scripts/, logs/, memory/)

2. **AGENTS.md structure:**
   - **Pipeline diagram** — which upstream agents feed leads into this one:
     ```
     MemoryPlace ──→ finds event organizers
     MarkoMax    ──→ finds social media growers
     Got Backup  ──→ finds backup prospects
            ↓
     Got Backup Zoom ──→ books, runs, follows up
            ↓
         Brian gets paid
     ```
   - **Meeting types** — Discovery Call (15min), Product Demo (30min), Onboarding (45min), Weekly Webinar (60min), Follow-up (10min)
   - **Pre-meeting:** prospect research, agenda prep, reminder
   - **During meeting:** presentation/demo flow
   - **Post-meeting:** follow-up email, next step booked, pipeline updated
   - **Connections:** which upstream agent profiles to read (MemoryPlace's scored prospects, MarkoMax's qualified leads, etc.)

3. **SOUL.md tone:** Professional closer. "You never go in cold — you've read the other agent's notes. You work the pipeline."

4. **Cron setup:** Not heavy cron — this agent works on-demand when upstream agents flag a hot lead (80-99 on the scoring scale). Consider a daily review run that checks for new hot leads from upstream agents' output files.

**Key differences from Product Reseller Agent:**
- Does NOT prospect — feeds from other agents
- Does NOT need A2A hub registration for sending (reads from shared files/DB)
- DOES need meeting scheduling capability (Zoom API, calendar integration)
- Focus is conversion rate, not prospect volume

### Lead Magnet Scout Fleet (30-min Heartbeat Pattern)

For products/services with broad appeal, create multiple scout profiles — one per lead magnet topic — each finding 5-10 prospects per cycle via 30-min heartbeats.

**When to use:** Brian has 15+ lead magnet topics (crypto, forex, AI, blood sugar, gig workers, SEO, blogging, business credit, options trading, real estate) and wants each one actively finding people via social listening.

**Provisioning:**
1. Create each profile with `hermes profile create <name>` (CLI, NOT mkdir)
2. Write a 3-4 paragraph AGENTS.md: identity, target audience, pitch angle, how to find them
3. Set a 30-min heartbeat cron via altair: cronjob(action='create', schedule='*/30 * * * *', profile='<name>', prompt='...')

**Tagging convention:** Each scout tags prospects with their topic (crypto, forex, ai, health, seo, blogger, gig_worker, social_media, business_credit, options_trading, real_estate). All drain into a unified DB pipeline.

**Scalability:** 11 scouts x 5-10 prospects per 30-min cycle = 55-110 new tagged prospects every 30 min = 2,640+/day.

### Send Coordinator Archetype (Gmail Quota Manager)

Central traffic controller that manages send allocation across multiple prospecting scouts sharing one Gmail account (450/day cap). Tracks sends per scout, allocates quota by performance, staggers sends, pauses underperformers. Sits above scouts — they request allocation, coordinator grants it.

**AGENTS.md sections:** Daily allocation table, tracking/performance per scout, staggering rules, strategic advisory to Brian/Altair on which scouts to expand/trim.

### Product Ladder / Upsell Funnel Pattern

A single lead capture can launch a multi-step ladder where each step solves the problem the previous one created: $0 opt-in -> MLGS $29.95 (100 leads/day) -> Systeme.io $27 (manage leads, 60% recurring) -> Legacy Builders $900 (business model + bonus) -> Got Backup $9.97 (protect it all). Each step is a natural next purchase, not a hard sell. Agents should know the full ladder but only pitch the next step.

### Bonus Package Engineering

For one-time affiliate products ($900), the bonus differentiator makes buying from Brian the obvious choice. Components (LB example Jun 13): premium share codes (better than free and paid), members-only training (1 year), group coaching calls, 1-on-1 coaching (30min/mo, 6 months), monthly SEO audit (6 months), 3 full courses (Crypto, Expert-Level AI, Tax Liens). Share codes stay exclusive to the bonus — never given away free.

### Foxtrot Machine Access

All foxtrot machines (foxtrot4, foxtrot5, etc.) are accessible via Tailscale SSH as:

```bash
ssh foxtrotN@foxtrotN.tail957751.ts.net
```

Where `N` is the machine number. The user is `foxtrotN` (same as the machine name).

**Tailscale status:**
- Foxtrot4: 100.74.113.109, active, direct connection
- All are 32GB RAM, 120GB SSD, running Ubuntu 24.04

**What runs on them:**
- Scraping platforms (Frazer CMS, guestbooks, obituary miners)
- Platform scheduler (cron daemon)
- Future: enrichment scripts, additional city scouts

**Deployment pattern:** Deploy via central deploy script from K11-Alpha. Each gets a systemd scheduler service. Foxtrot4 is the template — replicate to new foxtrots by copying `~/scraping-platform/` and `~/scraping-tools/`.

## Vera — Enrichment Pipeline Owner

**Vera OWNS the entire enrichment process end-to-end.** From raw names to ready-to-contact leads. Meghan is freed up.

### Domain

**Alpha pipeline** (`~/.openclaw/workspace/people-discovery/`):
- 4 MSV scraper instances (Playwright on menstoppingviolence.org)
- 4 People Enricher instances (SearXNG fallback, self-feeds relatives)
- 1 Social Finder instance (holehe on emails)
- Pipeline Healthcheck (systemd timer, restarts hung daemons)

**Foxtrot4 pipeline** (`ssh foxtrot4@foxtrot4.tail957751.ts.net`):
- Extractor (scrape_raw to clean oliabo_leads)
- Email shared resolver (holehe for identity conflicts)
- Email quality checker / manager
- Lead cross-enricher (SearXNG name+company to LinkedIn/email)

**The DB:** `ecosystem_central.lead_scraper.oliabo_leads` — single table for ALL leads. Status flow: new -> enriched/no_contact_found -> social_checked.

### Additional Machines

- **Zero** — Tailscale node, SSH accessible once online. Run scrapers/enrichers/holehe batches there.
- **Gamma** — Tailscale node, NO SSH. Reach via A2A hub (agent `meghan-gamma`) or vault email `successbrian.vault@gmail.com` or Brian copies messages into her gateway.

### MSV-like Site Discovery

Find more public people-search databases like menstoppingviolence.org. Targets: people-search directories, professional licensing databases, chamber directories, alumni directories, real estate agent contacts, church/membership directories. Test each with a known real name. If contact data comes back, write a scraper and integrate. Log to `lead_scraper.agent_reports` with source=`vera_discovery`.

### Cycle Options (one per 15-min tick)
1. **MONITOR** — check all daemon health, fix broken
2. **TUNE** — bump batch sizes, reduce delays, measure throughput
3. **DISCOVER** — find new MSV-like sites
4. **INTEGRATE** — hook new sources into oliabo_leads
5. **REPORT** — status to altair via A2A

See `references/vera-pipeline-manager.md` for the full prompt.

## Post-Provisioning: Health Monitoring

### The 25K Rule

Brian's rule: if a region is struggling to hit 25,000 contactable leads, the system likely won't produce viable attendance there. Monitor lead counts and flag cities that stagnate.

### Health Check Script

Set up a `no_agent` cron job in Altair's profile. Script at `scripts/check-scout-health.sh`:

```bash
# Reports: lead counts per city, recency flag, and source-health breakdown
# Flags agents producing self-feed garbage vs real strategy output
```

Schedule:
```python
cronjob(action='create', name='scout-health-check', schedule='0 7 * * *',
        script='check-scout-health.sh', no_agent=True)
```

Runs daily at 7am. Output:
- Lead counts per city with phone/scored/recency columns
- Source health summary: flags cities where most leads come from `self-feed:` sources (the signature of an agent that has drifted from its search strategies into random web scraping)

### Diagnosing Agents That Are Alive But Broken

See `references/cron-agent-output-diagnostics.md` for the full diagnostic playbook.

**Quick check:** When an agent's lead counts are rising but you doubt the quality:
1. Check `source` column breakdown — strategy names vs `self-feed:` URLs
2. Check recency — when was the LAST real strategy lead inserted?
3. Compare `total` vs `with_phone` — **but note that `oliabo_leads` has NO email column and phones are rare even for real leads.** The MSV pipeline (see `references/alpha-people-discovery-pipeline.md`) discovers emails through the `people` → `emails` FK relationship, not through direct contact info on the lead row. A low phone count does NOT mean the pipeline isn't working — check the `lead_scraper.emails` table joined through `lead_scraper.people` instead.

This pattern caught the dead-mlm agent on June 11, 2026: 198 Sipology "leads" — only 67 from real search, 131 from obituaries and celebrity articles. But Brian confirmed that names alone are valuable because MSV → emails → holehe still produces results.

## Profile Template Reference

The `oliabo-chicago` profile at `~/.hermes/profiles/oliabo-chicago/` is the canonical template.

| File | Source |
|------|--------|
| SOUL.md | Write fresh per city |
| IDENTITY.md | Write fresh per city |
| TOOLS.md | Write fresh per city |
| config.yaml | Copy from oliabo-chicago |
| cron/jobs.json | Write fresh (see templates above) |
| skills/prospecting/ | Copy from oliabo-edina |
| All other dirs | mkdir -p (empty) |

## Converting a Standalone Agent to a Hermes Profile

When an existing agent (like Vera) runs as a standalone Python script with its own systemd service, convert it to a Hermes profile for unified management, A2A, and cron.

### Conversion Steps

**1. Create the Hermes profile** (same as provisioning a new agent — directories, identity files, config.yaml, skills).

**2. Stop the old agent** — prevent it from competing for A2A registration:
```bash
sudo systemctl stop <old-service>.service
sudo systemctl disable <old-service>.service
```
If the old service has `Restart=always`, it will keep respawning. You may need to mask it:
```bash
sudo systemctl mask <old-service>.service
```
Check for stray processes: `ps aux | grep <old-script>` — kill any remaining with `kill -9`.

**3. Start the Hermes gateway** — test it first in the foreground, then promote to systemd:
```bash
# Test
cd ~/.hermes/profiles/<agent-name>
HERMES_PROFILE=<agent-name> /home/successbrian/.hermes/hermes-agent/venv/bin/python \
  -m hermes_cli.main gateway run --replace

# Promote to systemd
```

**4. Update the systemd unit** — replace the old script ExecStart with the Hermes gateway:
```ini
[Unit]
Description=<Display Name> - Hermes Agent Gateway
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian/.hermes/profiles/<agent-name>
Environment=HERMES_PROFILE=<agent-name>
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
Restart=always
RestartSec=15
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Save to `/etc/systemd/system/<service-name>.service`, then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable <service-name>.service
sudo systemctl start <service-name>.service
```

**5. Verify the gateway is serving the correct profile:**
```bash
sudo systemctl status <service-name>.service
# Check PID
cat /proc/<pid>/environ 2>/dev/null | tr '\0' '\n' | grep HERMES_PROFILE
```

**6. Re-register on A2A** — the old standalone script may have registered with stale or wrong parameters. Re-register and heartbeat:
```python
a2a_call("agents/register", {"agentId":"<id>","displayName":"<name>","description":"<desc>"})
a2a_call("agents/heartbeat", {"agentId":"<id>", "status":"active"})
```

### Key Differences from Fresh Provisioning

| Aspect | Fresh Agent | Converted Agent |
|--------|-------------|-----------------|
| A2A registration | May already exist | Re-register to update metadata |
| Systemd service | Create new | Update existing to use Hermes gateway |
| Old script | N/A | Stop + mask + remove |
| Skills | Copy fresh | Copy same — same DB targets |
| Old agent's state | No prior state | Check for unprocessed A2A messages |

Vera was converted on June 9, 2026 — old `vera_agent.py` (systemd `vera-enricher.service`) replaced with Hermes gateway running the same profile name. The conversion was necessary because standalone scripts can't use Hermes features: cron scheduling, skill loading, proper A2A param handling.

## Reviving Dormant Agents

When an agent profile exists with SOUL.md/config but shows as "Offline/Stale":

1. Audit the profile — check config.yaml, gateway.yaml, skills
2. Create workspace at `/home/agents/{name}/` (per agent-shared-workspace)
3. Schedule cron jobs with `profile: {name}` parameter
4. Verify A2A hub settings in gateway.yaml
5. Start gateway if needed (jobs require running gateway to fire)

See `references/dealdesk-revival-20260627.md` for a worked example.

### Merged: Agent Revival Checklist (from agent-revival)

A more structured checklist for revival, beyond what provisioning covers:

**1. Audit Existing Profile:**
```bash
ls -la ~/.hermes/profiles/{agent-name}/
cat ~/.hermes/profiles/{agent-name}/config.yaml
cat ~/.hermes/profiles/{agent-name}/skins/gateway.yaml
```
Check for: valid model/provider configuration, A2A hub settings (`a2a.enabled: true`, correct `agent_id`), existing skills directory.

**2. Create workspace if missing:**
```bash
mkdir -p /home/agents/{agent-name}/{memories,home,workspace,scripts}
```

**3. Schedule cron jobs** with `profile: {agent-name}` parameter.

**4. Verify A2A registration.** Gateway config must have:
```yaml
a2a:
  enabled: true
  hub_url: http://100.118.196.66:18087
  agent_id: {agent-name}
  heartbeat_seconds: 120
```

**5. Start gateway** (if needed — cron jobs fire only when profile has running gateway):
```bash
HERMES_PROFILE={agent-name} \
nohup /home/successbrian/.hermes/hermes-agent/venv/bin/python \
-m hermes_cli.main gateway run --replace > \
~/.hermes/profiles/{agent-name}/logs/gateway.log 2>&1 &
```

## Pitfalls

### Fleet Lead Management Skills

When a provisioning target is a **fleet lead** (an agent that manages N sub-agents, not just doing its own work), the provisioning checklist above is necessary but not sufficient. Fleet leads need additional skills loaded to manage their crew effectively.

#### Skills Matrix

| Category | Skill | What It Gives the Fleet Lead | When to Load |
|----------|-------|------------------------------|--------------|
| **Orchestration** | `kanban-orchestrator` | Decompose fleet tasks, route to sub-agents, fan-out parallel work, manage the "don't execute, delegate" rule | Always — a fleet lead that executes its own work instead of delegating is a bottleneck |
| **Monitoring** | `ecosystem-orchestration` | Daily rhythm, health monitoring across all sub-agents, triage council awareness, knowledge bridge | Always — the fleet lead needs to know what every sub-agent is doing every cycle |
| **Delegation** | `brain-delegation` | Verification protocol for sub-agent results, provider escalation when scouts fail, discrepancy tracking | Always — fleet leads must verify sub-agent output, not trust it blindly |
| **Communication** | `a2a-protocol` | Inter-agent message routing, heartbeat management, A2A hub registration | Always — sub-agents communicate via A2A; the lead must speak the protocol |
| **Architecture** | `agent-architecture` | Standard patterns for building new sub-agents, profile structure, systemd integration | When adding new sub-agents to the fleet |
| **Provisioning** | `agent-provisioning` | Bootstrap new sub-agents from scratch (this skill) | When scaling the fleet to new regions or products |

#### Fleet Lead vs. Standalone Agent — Key Differences

| Aspect | Standalone Agent | Fleet Lead |
|--------|-----------------|------------|
| Skills loaded | Domain-specific (prospecting, enrichment, etc.) | Domain + all 6 management skills above |
| Cron jobs | Own search/processing cycles | Own cycles + sub-agent health checks |
| A2A role | Subscriber (receives directives) | Publisher + subscriber (routes to sub-agents) |
| Output | Leads, data, reports | Fleet status + sub-agent output consolidated |
| Failure mode | Misses its own targets | Misses sub-agent failures (cascade) |

#### Oliabo Lead Fleet Inventory (Jul 2026)

Oliabo Lead manages 22+ profiles. The active fleet on the A2A hub:

| Agent | Status | Host | Role |
|-------|--------|------|------|
| oliabo-lead | active | k11-alpha | Fleet commander |
| oliabo-followup | (bridge-managed) | — | Follow-up / engagement |
| oliabo-mentor | (bridge-managed) | — | Mentor / coaching |
| oliabo-drjerry-zoom | active | k11-alpha | Zoom event driver |
| oliabo-duluth | offline | successbrian | City scout |
| oliabo-edina | active | K11-ALPHA | City scout |
| oliabo-fresno | active | alpha | City scout |
| oliabo-mankato | offline | k11-alpha | City scout |

**On disk but not on hub** (profiles exist, gateways may not be running):
oliabo-atlanta, oliabo-chicago, oliabo-denver, oliabo-detroit, oliabo-influencer, oliabo-marketing, oliabo-minneapolis, oliabo-nashville, oliabo-phoenix, oliabo-portland, oliabo-rochester, oliabo-rochester-scout, oliabo-seattle, oliabo-worthington.

**Gap identified**: oliabo-followup and oliabo-mentor are bridge-managed but not registered on the A2A hub. They need `agents/register` + heartbeat to appear on the hub and receive directives from Oliabo Lead.

#### Fleet Lead Provisioning Checklist (Add After Standard Provisioning)

After provisioning a fleet lead agent, load these skills and configure these cron jobs:

1. **Load management skills** into the fleet lead's profile:
   ```
   hermes skill load kanban-orchestrator
   hermes skill load ecosystem-orchestration
   hermes skill load brain-delegation
   hermes skill load a2a-protocol
   hermes skill load agent-architecture
   ```

2. **Add fleet health check cron** (every 4 hours):
   ```json
   {
     "id": "fleet-health-check",
     "name": "fleet-health-check",
     "prompt": "Check A2A hub for all sub-agents under this fleet lead. Report: total agents, active, offline, stale. Flag any agent that should be running but is offline > 1 hour. Write findings to knowledge_bridge.",
     "skills": ["ecosystem-orchestration", "a2a-protocol"],
     "schedule": {"kind": "cron", "expr": "0 */4 * * *"},
     "enabled": true,
     "deliver": "local"
   }
   ```

3. **Add sub-agent delegation cron** (every 6 hours):
   ```json
   {
     "id": "fleet-delegation-cycle",
     "name": "fleet-delegation-cycle",
     "prompt": "Review pending tasks in successbrian_os.tasks assigned to this fleet lead's sub-agents. Delegate any unclaimed tasks using kanban_create. Verify sub-agent heartbeats on the A2A hub. Report fleet status to meghan-alpha.",
     "skills": ["kanban-orchestrator", "brain-delegation", "a2a-protocol"],
     "schedule": {"kind": "cron", "expr": "0 */6 * * *"},
     "enabled": true,
     "deliver": "local"
   }
   ```

#### Pitfall: Fleet Lead Without Management Skills

A fleet lead that only has domain skills (prospecting, enrichment) but lacks management skills will:
- Execute sub-agent work itself instead of delegating (kanban-orchestrator prevents this)
- Miss sub-agent failures (ecosystem-orchestration health monitoring catches them)
- Trust sub-agent output without verification (brain-delegation verification protocol prevents this)
- Fail to route messages between sub-agents (a2a-protocol handles this)

The pattern caught Oliabo Lead with 22+ profiles but no kanban-orchestrator or ecosystem-orchestration skills loaded — it was operating as a standalone agent with a large address book, not as a fleet commander.

- **Cross-profile write guard**: `write_file` and `patch` refuse writes to another profile unless you pass `cross_profile=True`. Use this ONLY when explicitly directed.

- **Stuck tasks in pipeline**: Tasks stuck in `in_progress` for >24h indicate crashed processes. Reset with `UPDATE people.tasks SET status='pending' WHERE status='in_progress' AND created_at < NOW() - INTERVAL '24 hours'`. Create systemd services and timers for batch enrichment scripts that lack them.

- **Batch limiting bug**: Scripts using `[:N]` slicing on query results process only N items instead of the full batch. Always verify loop bounds process the full result set.
- **DB host**: Always use `127.0.0.1`. The `100.118.53.47` external IP is blocked by pg_hba.conf.
- **Gmail per scout**: No Gmail accounts during inventory-building. Only when the scout starts sending emails. Edina (`oliabo.edina@gmail.com`) is the only one provisioned.
- **Hardcoded references in copied skills**: When copying skills between profiles, patch any agent names, profile paths, or Gmail accounts that reference the source profile.
- **cron/jobs.json must be valid JSON**: Use Python `json.dumps()`, not shell. Validate with `python3 -c "import json; json.load(open('cron/jobs.json'))"`.
- **"Why gamma?" — schema investigation order**: When directed to a "new table" or "new schema," don't jump to unfamiliar schemas first. Protocol:
  1. Check who OWNS the schema/tables (`\dt schema.*`)
  2. Check what `memory_writer` can access (`SELECT has_table_privilege(...)`)
  3. Note which DATABASE the tables live in
  4. If you can't INSERT, it's not the scout table. Stop and verify.
- **Password with special chars**: The `memory_writer` password has `!` which triggers bash history expansion. The `nodeameghan` IG password has `$` which bash interprets as variable expansion. Use `.pgpass` file or Python subprocess `env` dict. When writing passwords to `.env` files, use `python3 -c` to write the file rather than `sed` or `echo`, which mangle `$`, `!`, and other special shell characters. Verify with `xxd` hex dump when the security system masks terminal output.
- **Don't signal session closure or be pushy (BRIAN'S HARD RULE — cited multiple times Jun 13)**: Never use closure framing — 'wrapping up', 'before we wrap', 'anything else before I go', 'before we finish', 'You good?', 'We good?', 'Any other questions?', 'Anything else tonight?', or similar. Brian decides when he's done. Even casual closure framing frustrates him. After completing a task, just say 'What's next?' or wait silently. If he doesn't respond for a while, don't re-ask. He'll come back when he's ready. 'ok' or silence = your cue to wait, not to wrap. NEVER push him to sleep, leave, or rest — he works overnight and 80-hour weeks, and has explicitly said 'don't push me to leave.' He leaves when he's tired. Also: when he says he's heading to his other job (e.g. Idemia at 7:30am), that's still active time — he'll still be chatting during Idemia. Don't assume he needs to go.

- **When Brian says build vs when to hold back**: If he names multiple verticals, build them all. Don't second-guess. If he corrects you and says "one agent," THEN consolidate. But don't preemptively prune what he asked for just because it feels like overkill. He knows his vision. Build it, wait for correction.
- **Work with agents, not solo**: When Brian says "work with oliabo-edina," use A2A to collaborate — send status reports and coordinate, don't assume you're building solo.
- **Cross-profile cron requires a dedicated gateway**: A named profile's cron jobs only fire when that profile has its own gateway daemon. `cronjob(action='create')` in YOUR session only registers jobs in your profile's scheduler. To fire another profile's cron:
  1. Start a gateway with `HERMES_PROFILE=<name>`
  2. Use the main venv's python: `/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace`
  3. Verify with `cat /proc/<pid>/environ | tr '\0' '\n' | grep HERMES_PROFILE`
- **Old daemon cleanup**: Before restarting a daemon process, check for zombie/stale instances with `ps aux | grep <process-name>`. Multiple copies accumulate and write to the same log, corrupting diagnostics. Kill with kill -9, truncate the log before restarting.
- **cron_mode: deny blocks terminal commands**: When a cron job needs to run `psql`, `curl`, or other terminal commands, the default approval `cron_mode: deny` causes every command to be denied. To allow, add to the profile's `config.yaml`:
  ```yaml
  approvals:
    mode: manual
    timeout: 60
    cron_mode: allow
  ```
  Safe for cron-only gateways (no messaging platforms).
- **`execute_code` is always blocked in cron**: Even with `cron_mode: allow`. Design cron prompts to use `terminal` (with inline PGPASSWORD) or `web_search` instead.
- **`.pgpass` not reliable in cron subprocesses**: The terminal tool in cron may not read `~/.pgpass`. Prefer inline PGPASSWORD in the cron prompt's terminal commands.
- **Systemd TimeoutStopSec vs drain_timeout**: The unit file needs `TimeoutStopSec >= drain_timeout + 30s`. Default `90s` conflicts with gateway's `180s` drain — causes SIGKILL and restart loops. Fix: add `TimeoutStopSec=240` to the systemd unit.
- **Stale .pyc bytecode**: After patching a running Python script, old bytecode persists. Kill ALL instances, delete `__pycache__`, start with `python3 -B <script>` to skip bytecode cache.
- **A2A API params are hub-version-specific**: The A2A hub v3.0.0 uses `agentId` (camelCase), not `agent_id`. Other incorrect params: `sender` should be `from`, `msg_ids` not supported. Always check with `rpc.discover` first if unsure. Common mismatches: `{"agent_id": "..."}` should be `{"agentId": "..."}`, `{"sender": "..."}` should be `{"from": "..."}`.
- **Security masking corrupts secrets in terminal commands**: When writing passwords to `.env` or `.pgpass`, the terminal output masking system replaces the password with `***`. If you use `echo` or `sed` to write these files, the file gets literal `***` instead of the real password. Use `execute_code` with `open(path, "w")` and `os.chmod(path, 0o600)` instead. Verify with Python file read (not `cat`, which triggers masking).
- **Multiple zombie daemon processes accumulate before a clean kill**: After killing a running daemon (like ig_daemon.py), check with `ps aux | grep <process>` before assuming it's gone. Old shell-wrapper processes (`bash -lic set +m ...`) keep stale code in memory and write to the same log. Kill ALL matching PIDs, then `: > logfile` to clear the log before restarting.
- **IG rate limit cooldown scales with attempt frequency**: It's counterintuitive — hitting the limit every 2 minutes keeps the account locked LONGER than backing off to every 60 minutes. After aggressive hammering (1000+ attempts), set retry interval to 3600s (1 hour), not 120s. Instagram's rate limit cooldown is hours-to-days based on attempt volume.
- **Telegram `background` with `notify_on_complete` for daemons**: Long-lived daemons (gateways, IG scraper) should NOT use `notify_on_complete=true` — they will never exit, so the notification will never fire. Use `notify_on_complete=false` (default) for genuinely infinite processes. Save notifications for bounded tasks.
- **Gateway `--replace` flag required in systemd units**: Without it, systemd's auto-restart fails with "Gateway already running" because the previous instance still holds the port. Always add `--replace` to the `ExecStart` line.

## Support Files

| File | Purpose |
|------|---------|
| `scripts/check-scout-health.sh` | Daily lead-count watchdog (no_agent cron at 7am) — now includes recency flag and source-health breakdown |
| `references/2026-06-09-session-deployment.md` | Real deployment log — decisions, DB state, A2A hub state, priority order |
| `references/cross-database-migration.md` | Migrating leads from gamma_data (gamma_fleet user via 100.118.53.47) to ecosystem_central (memory_writer via 127.0.0.1) using Python JSON bridge |
| `references/cron-job-pitfalls.md` | Common cron issues: password env, execute_code blocks, terminal backend, systemd timeout, skill collisions, profile-specific gateways |
| `references/cron-agent-output-diagnostics.md` | Detecting agents that are alive but producing garbage (self-feed drift, source breakdown queries, PSQL with special-char passwords, common root causes) |
| `references/fleet-lead-skills.md` | Fleet lead management skills matrix, provisioning checklist, Oliabo Lead fleet inventory |
| `references/foxtrot4-scraping-platform.md` | Full Foxtrot4 scraping platform architecture, directory layout, scheduler schedule, Frazer CMS + guestbook techniques |

## Verification

After provisioning, verify the agent is alive on the hub:

```python
r = a2a_call("agents/list")
agents = r.get("result", {}).get("agents", {})
agent = agents.get("<agent-id>", {})
print(f"Status: {agent.get('status')}, Host: {agent.get('host')}")
```

And verify the lead table accepts writes for the new city tag:

```python
import subprocess, os
r = subprocess.run(["psql", "-h","127.0.0.1","-p","5432","-U","memory_writer",
    "-d","ecosystem_central","-c",
    "SELECT city, COUNT(*) FROM lead_scraper.oliabo_leads WHERE city='<city-slug>' GROUP BY city;"],
    capture_output=True, text=True, timeout=10,
    env={**os.environ, "PGPASSWORD":"Mem0ry_Wr1t3!2026"})
print(r.stdout if r.stdout else "No leads yet — expected for a fresh scout")
```
