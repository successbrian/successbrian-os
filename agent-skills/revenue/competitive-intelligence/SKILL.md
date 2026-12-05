---
name: competitive-intelligence
description: Evaluate competitors -- gaps, positioning, battlecards.
tags: [competitive-analysis, positioning, saas, mlm, battlecards, market-research]
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Competitive Intelligence -- Class-Level Skill

## When to Use
- Evaluating a direct competitor before building/positioning your product
- Creating battlecards for sales/marketing teams
- Finding feature gaps to exploit in your roadmap
- Validating pricing and packaging strategy against market

## Workflow

### 1. Reconnaissance (Public-Facing Only)
- **Marketing site scrape** -- Use browser automation to capture: pricing, feature claims, testimonials, FAQ, demo videos
- **Search for reviews/demos** -- YouTube, Reddit, niche forums, affiliate reviews
- **Sign up for trial** (if gated) -- Document builder UX, mobile render, analytics depth, export capability
- **Interview users** -- Find 2-3 actual users via LinkedIn/testimonials for screenshare

### 2. Feature Deconstruction
Create a **Feature Matrix** with three columns:
| Feature | Competitor Has? | Evidence | Our Opportunity |
|---------|-----------------|----------|-----------------|
| Funnel builder | Yes/No/Partial | Quote + URL | Skin-aware, A/B tested, multi-step |
| Email sending | Yes (built-in, limited) | Pricing page: 100/1k/unlimited | BYO provider, unlimited, your reputation |

**Critical:** Verify claims. Marketing copy often overstates ("lead capture flows" = may be single LinkMate page, not full funnel builder).

### 3. Positioning Matrix
Map competitor vs. you on 8-12 dimensions:
- Core promise (daily planner vs. profit engine)
- Primary user (overwhelmed rep vs. data-driven builder)
- Funnel pages (generic vs. vertical-specific)
- Analytics (pipeline stages vs. ROI/attribution/cohort)
- Traffic integration (none vs. native)
- Education layer (tasks only vs. content + CRM)
- Email (built-in locked vs. BYO agnostic)
- Team features (onboarding vs. recruiting dashboard)
- Compliance (none vs. shield)
- Data ownership (unknown vs. API-first)
- Pricing (flat vs. tiered + free)
- Verticalization (generic vs. skin-aware)

### 4. Gap Analysis to "Kill Shots"
Identify 5-8 features the competitor **cannot easily copy** due to:
- Architectural lock-in (their email sender vs. your BYO)
- Missing infrastructure (no traffic marketplace)
- Content moat (no investing education engine)
- Strategic conflict (generic vs. your skin-aware verticalization)

### 5. Battlecard Output
Produce a single document with:
- Competitor overview (founder, funding, team size, traction signals)
- Feature matrix (verified claims only)
- Positioning matrix (side-by-side)
- Kill shots (your unique advantages)
- Pricing comparison
- Marketing angles/headlines
- Intel gaps (what needs human verification)
- Roadmap priorities (phased)

## Pitfalls & Corrections

### Do Not Trust Marketing Copy
> **Session lesson:** SAGA claimed "ready-to-share info pages" -- assumed full funnel builder. Actual: single-page LinkMate + basic lead capture. Always verify by trial or user interview.

### Do Not Assume Missing Features
> **Session lesson:** Assumed SAGA had NO funnel pages, NO analytics, NO email. Was wrong on all three. Always check pricing page + features page + How It Works page systematically.

### Do: Triangulate from Multiple Sources
- Marketing site (claims)
- Pricing page (limits = real constraints)
- How It Works / Features page (implementation detail)
- Testimonials (use cases = real workflows)
- Trial/demo (ground truth)

### Do: Capture "What We Can't See" Explicitly
Create an "Intel Gaps" section listing exactly what requires login/trial/user interview. Don't guess.

### Do: Map to Your Product Architecture
Every gap should map to a specific feature/roadmap item in YOUR product. Generic "better analytics" to "Funnel ROI dashboard with traffic source attribution + cohort analysis."

### Do: Build Contradiction Detection Into Your Intel Loop
**NEW — Session 2026-08-14:** Competitive intelligence decays. Facts change, pricing shifts, features launch. Add a **Contradiction Detection & Resolution (CDR)** module to your daily intelligence pipeline:

1. **Internal Scan** — Extract (entity, attribute, value, source, timestamp) from all docs. Flag conflicts (numeric, boolean, temporal, semantic, cross-workspace).
2. **Web Evidence Gathering** — For each contradiction, search official sources: `"{entity} {attribute} official"`, `"{entity} {attribute} 2026"`, `site:{official_domain} {attribute}`.
3. **Brian Authority Override** — Web evidence is ADVISORY. Brian's knowledge is AUTHORITATIVE. Present contradiction + web verdict + "Accept / Override / Defer" choice.
4. **Learn Source Weights** — Track Brian overrides vs. web acceptances. Calibrate source authority per domain.

**Live test this session:** Detected "SAGA has no email" (Brian belief) vs. SAGA pricing page showing email at ALL tiers (100/1K/∞ mo). Web confirmed. Updated competitive positioning: SAGA = built-in email WITH limits, ContactFlowCRM = BYO unlimited.

**Live test this session:** "Le-Vel $110/mo 5-pill pack" (Brian belief) vs. web showing core 3-step = ~$171-208/mo autoship, DFT DUO products $102-112 retail. No exact 5-pill pack found. Deferred to Brian canonical.

See `references/dkis-contradiction-detection-module.md` for full CDR architecture.

## Tool Patterns

### Browser Automation for Gated Apps
```python
# 1. Hit marketing site + pricing + features + about
# 2. Click "Learn More" buttons to expand sections
# 3. Try /login, /signup, /demo, /app, /dashboard paths
# 4. If trial available -> create throwaway account -> document builder
# 5. Screenshot mobile viewport for responsiveness check
```

### Search for User-Generated Content
```
site:youtube.com "competitor name" demo
site:reddit.com "competitor name" review
"competitor name" "frazer brookes" tutorial
```

### GitHub Competitor Discovery (source-first — beats web_search)
For "who else is building X" on emerging/AI topics, web_search often returns
irrelevant results (term collision — e.g. "background agents" → wallpaper/image
sites). Use the GitHub CLI directly: source-first, star-sorted, fast, and returns
real repos with traction signals.

```bash
gh search repos "background agent" --sort stars --limit 20 \
  --json fullName,stargazersCount,description | python3 -c \
  "import sys,json; [print(r['fullName'],'★'+str(r['stargazersCount']),(r['description'] or '')[:90]) for r in json.load(sys.stdin)]"
```
Deep-dive a hit:
```bash
gh repo view <owner>/<repo> --json description,visibility,pushedAt,stargazerCount
gh api repos/<owner>/<repo>/contents        # top-level file tree
gh api repos/<owner>/<repo>/commits --jq '.[0:5][] | .sha[0:7]+" | "+.commit.message'
```
Stars ≈ traction proxy, but a 0-star repo with solid code is still a pre-product
signal. Note `pushedAt` (recently maintained vs. abandoned) as a second signal.

### Structured Note-Taking Template
Use the reference file `references/competitive-analysis-template.md` for consistent output.

## Reference Files
- `references/competitive-analysis-template.md` -- Standardized output structure
- `references/saga-competitive-intel-2026-08-14.md` -- SAGA vs ContactFlowCRM case study (this session)
- `references/saga-competitive-intel-2026-08-14-cdr-update.md` -- CDR live test: SAGA email contradiction RESOLVED (web confirmed email at all tiers: 100/1K/∞ mo), ContactFlowCRM email = Brian canonical (0 native), Le-Vel pricing = web shows core 3-step ~$171-208/mo autoship, no $110 5-pill pack found
- `references/le-vel-thrive-pricing-20260814.md` -- Le-Vel Thrive pricing from web: core Classic 3-step = $208 retail / ~$171 autoship; Elite = higher; DFT DUO products $102-112 retail closest to Brian's $110
- `references/dkis-contradiction-detection-module.md` -- CDR module: detects contradictions (numeric, boolean, temporal, semantic, cross-workspace), gathers web evidence (official sources prioritized), presents to Brian for authority override
- `references/dkis-daily-knowledge-system.md` -- DKIS architecture: daily autonomous competitive intelligence across all workspaces
- `references/systemeio-partnership.md` -- Systeme.io repositioned from competitor to partner: 60% lifetime recurring affiliate
- `references/ai-agent-market-senior-vp-2026-09-16.md` -- AI-agent market landscape for the Senior VP Agent: background agents / async tools / agent inbox repos (with stars), and the "decouple conversation layer from execution layer" positioning wedge (Altair chat front + headless Lyra worker)
- `references/harness-arena-eval-2026-09-19.md` -- Harness Arena evaluation: 6 harnesses (Claude Code, Codex CLI, OnDemand, Hermes Agent, OpenClaw, opencode), 222 tasks/171 runs, blind Elo scoring. Action: score daily, leaderboard weekly, custom benchmark monthly. AA-Briefcase most relevant bench for our ecosystem.

## Harness Arena — Agent Benchmark

Harness Arena (harness-arena.ai) is a blind evaluation platform for AI harnesses (autonomous agents). Think Chatbot Arena for agent capability, not chat. Hermes Agent is one of 6 harnesses being scored.

**Current state (Sep 19 2026):** 222 tasks, 6 harnesses, 171 runs.
**Harnesses:** Claude Code, Codex CLI, OnDemand (app.on-demand.io = agent-as-a-service "Build, deploy, scale AI agent tools"), Hermes Agent, OpenClaw (346k+ GitHub stars, YC-backed, Satya/Sama/Elon publicly backing), opencode.
**Scoring:** Blind, Elo ratings, identical conditions (same model, isolated workspaces), identity revealed only after scoring.
**Integration:** Tightly linked with Artificial Analysis benchmarks — AA-Briefcase (agentic knowledge work: spreadsheets, presentations, memos), Zapier AutomationBench (SaaS workflows), GDPval (44 occupations, 9 industries), APEX-Agents (long-horizon cross-application tasks), EnterpriseOps-Gym (stateful enterprise workflows).

**How we use it:**
- **Daily (5 min):** Check evaluate page for new tasks, note which harnesses compete and on what models
- **Weekly (10 min):** Check leaderboard, track Hermes Elo movement
- **Monthly (deep dive):** Review AA evaluations relevant to our domain (esp. AA-Briefcase — tests the exact knowledge work our agents do)
- **ONE-TIME:** Submit custom benchmark from our actual workflows (deal analysis, prospecting quality, enrichment evaluation) via Excel dataset upload

**Why it matters:** Third-party blind validation of our agent stack vs Claude Code and Codex CLI. Credibility asset for $495/mo coaching + custom builds business model. Free competitive intelligence on top agents in the world. With only 171 runs, early scores have outsized Elo impact.

**Open question:** OnDemand specifics unverified — app.on-demand.io tagline: "Build, deploy, scale AI agent tools instantly." Agent-as-a-service platform.

## Related Skills
- deep-research-methodology -- Multi-round research for complex topics
- domain-vetting -- Conversational domain evaluation (different: qualitative, not feature-by-feature)
- intelligence-scouting -- Building 24/7 intel DBs (different: ongoing monitoring vs. point-in-time analysis)
- mlm-skin-system -- Brian's MLM skin architecture (skins feed into ContactFlowCRM)
- mlm-skin-naming -- Brian's skin naming DNA (Streemz family, domain checks)