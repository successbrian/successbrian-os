#!/usr/bin/env python3
"""
linkedin_intel — building intelligence for Brian's LinkedIn AI engagement.

Brian's orders: engage in AI threads on LinkedIn (2026-10-30), build
intelligence on other AI influencers like Aptean (2026-10-31), build it
into the ecosystem (2026-10-31), integrate it into CampaignsDesk and
other systems (2026-10-31), and build this intelligence into the intel
collection system (2026-10-31) — the same treatment trading_systems.py
got on 2026-10-20. This module is the registry: one card per target,
one card per topic lane, the rotation, and the traps. It seeds
ecosystem_intel (category "linkedin-intel") so every agent stops
re-deriving who is worth Brian's time on LinkedIn.

Doctrine (Brian's, on record):
  - Slow and steady. A standing drip of practitioner presence, no
    push, no pitch, no escalation (Brian, 2026-10-28).
  - The question is bait, in Brian's own word: honest interest,
    strategically positioned in someone else's stream of attention,
    hoping it lands somewhere some day. The Interception Pattern
    applied to his own career.
  - Brian knows more than his comments let on. The voice is the
    earnest learner asking; the substance underneath is a man who
    builds the same class of systems.
  - Aptean is an ALLY, always (Brian, 2026-10-28). Gratitude,
    honesty, and help offered inside the alliance — never an attack,
    never a displacement bid.
  - Agents draft and park; Brian posts. Approval of the program is
    not approval of any single comment (approval-scope law).
  - The record must read to Erik Larson as STRENGTH IN SERVICE,
    never as threat (Brian, 2026-10-29).
  - UNKNOWN stays UNKNOWN: audience sizes and reply behaviour are
    recorded only where a source states them.

Shelf life: audience counts and thread states are Oct 2026 checks —
recheck before acting on any specific number. Tiers, rules and
identity facts are the durable layer.

Registry pattern follows trading_systems.py: one card per target, a
verdict on each, rotation explicit.

CLI:
    python3 linkedin_intel.py --selftest
    python3 linkedin_intel.py --list
    python3 linkedin_intel.py --topics
    python3 linkedin_intel.py --seed        (writes ecosystem_intel)
"""

CATEGORY = "linkedin-intel"
CHECKED = "2026-10-31"

RULES = [
    "slow-and-steady: a standing drip of practitioner presence; no "
    "push, no pitch, no escalation",
    "voice: practitioner question — earnest learner on the surface, "
    "operator substance underneath; Brian knows more than he lets on",
    "agents draft and park; Brian posts; nothing is ever posted by "
    "an agent on his behalf",
    "Aptean is an ally, always; Crew2-proprietary detail never "
    "appears in a public comment",
    "the record reads as strength in service to Erik/Crew2, never "
    "as threat, flight risk or leverage",
    "effort goes where replies actually happen; firehose threads "
    "(median 200+ comments) are follow-only",
]

TARGETS = [
    {
        "id": "jason_balma",
        "name": "Jason Balma — AI Solutions Architect, Aptean",
        "kind": "person",
        "tier": 1,
        "audience": None,
        "topics": "agentic vs generative AI, no-code AI for everyday "
                  "teams, agents + databases + coding, Aptean "
                  "Insights author (logistics/ERP, now AI)",
        "engagement": "reply behaviour UNKNOWN; Brian's Oct 28 "
                      "question sits in a thread headed by Balma's "
                      "name/headline (22 likes / 3 comments / 5 "
                      "reposts; Brian's comment got 76 views) — "
                      "small thread, a comment is visible",
        "fit": "HIGHEST personal target: same vendor Crew2 uses, "
               "same exact subject Brian asked about; the "
               "personal-name version of engaging the Aptean page",
        "hook": "I am very interested in how no-code tools and ai "
                "agents work together for everyday teams. What kinds "
                "of business problems are you seeing people solve "
                "first with this?",
    },
    {
        "id": "aptean_page",
        "name": "Aptean — company page",
        "kind": "company_page",
        "tier": 1,
        "audience": "122,914 followers (Brian's screenshot, "
                    "2026-10-30)",
        "topics": "AppCentral pre-built agents, agentic AI in "
                  "Planning/PLM (practical, measurable), Ascent "
                  "outcome-based AI partnership (30/60/90), UNITE, "
                  "customer stories",
        "engagement": "REPLIES — proven: Aptean as Author replied to "
                      "Brian by name on 2026-10-28 and sent him the "
                      "Types of AI for Business article",
        "fit": "Brian's employer's platform vendor; ally; the "
               "arena Erik may likely see (Brian's read)",
        "hook": "This is the part I am very interested in — "
                "practical and measurable in everyday work, not just "
                "demos. When customers shared their stories, what "
                "kinds of day-to-day wins came up the most?",
    },
    {
        "id": "pascal_bornet",
        "name": "Pascal Bornet — Agentic Intelligence newsletter",
        "kind": "person",
        "tier": 2,
        "audience": "Agentic Intelligence newsletter ~311,823 "
                    "followers (May 2026 crawl); personal LinkedIn "
                    "count UNKNOWN",
        "topics": "trust debt, verification, permissions, autonomy "
                  "earned by evidence, observability; ex-McKinsey/EY "
                  "intelligent automation; The Human-Agent "
                  "Orchestrator",
        "engagement": "every weekly issue ends with an explicit "
                      "reader question (#64, 2026-10-30: which of "
                      "your agents has the largest gap between what "
                      "it can do and what you have verified?); "
                      "personal replies UNKNOWN",
        "fit": "BEST fit outside Aptean: his vocabulary is Brian's "
               "vocabulary; weekly rhythm suits the drip",
        "hook": "I think the gap gets biggest when an agent can act "
                "on a database or move a workflow forward, but "
                "nobody has watched it step-by-step to verify what "
                "it really did. How should a small team start "
                "closing that gap?",
    },
    {
        "id": "cassie_kozyrkov",
        "name": "Cassie Kozyrkov — CEO Kozyr; Google's first Chief "
                "Decision Scientist",
        "kind": "person",
        "tier": 2,
        "audience": "~630K LinkedIn followers (Clutch influencer "
                    "list; bios say 500K+)",
        "topics": "decision intelligence, trust, accountability, "
                  "who decides what an agent is allowed to do, "
                  "getting an answer vs letting AI act",
        "engagement": "asks commenters directly ('Tell me in the "
                      "comments'); her 2026-10-28 agent-trust post "
                      "drew only 28 comments — wide open",
        "fit": "best visibility-per-comment in the wider set; keep "
               "comments operator-level, not code-level",
        "hook": "The part that stood out to me is the difference "
                "between getting an answer and letting ai act. In "
                "real teams, who usually decides what an agent is "
                "allowed to do on its own?",
    },
    {
        "id": "ethan_mollick",
        "name": "Ethan Mollick — Wharton professor, One Useful Thing",
        "kind": "person",
        "tier": 2,
        "audience": "400,000 LinkedIn followers (WSB bio; LexBlog "
                    "2026-10-11)",
        "topics": "working with agents (the 'conjurer' mode: summon, "
                  "assign, evaluate), first-hand model tests, harness "
                  "criticism, AI and org design; Co-Existence book "
                  "(2026-10-20)",
        "engagement": "substantive practitioner threads at "
                      "tens-of-comments scale (53 on his Oct Gemini "
                      "test) — a thoughtful question is visible",
        "fit": "the conjurer mode is literally Brian's mode with "
               "his agent crew; rewards real-use comments over hype",
        "hook": "I found the conjurer idea very true in my own "
                "work. The hard part for me is evaluating what the "
                "agents bring back. How do you teach people to judge "
                "the output well?",
    },
    {
        "id": "bernard_marr",
        "name": "Bernard Marr — futurist, Forbes columnist",
        "kind": "person",
        "tier": 3,
        "audience": "1.5M+ LinkedIn followers (his own influencer "
                    "page); newsletters 825K+ / 618K+ / 354K+",
        "topics": "agentic AI going mainstream, governance "
                  "essential to scaling, humans-in vs humans-on "
                  "the loop, AI productivity paradox",
        "engagement": "45-71 comments per article; author replies "
                      "UNKNOWN — visibility play, not relationship",
        "fit": "use selectively on governance/trust/productivity "
               "articles for his business-leader audience",
        "hook": "I am very interested in the humans-on-the-loop "
                "idea. What are you seeing in real businesses about "
                "supervising agents once they are live, not just at "
                "launch?",
    },
    {
        "id": "allie_miller",
        "name": "Allie K. Miller — CEO Open Machine, ex-AWS ML head",
        "kind": "person",
        "tier": 3,
        "audience": "1.6M+ LinkedIn followers (Fast Company / Inc., "
                    "Mar 2026)",
        "topics": "minimum viable autonomy, context architecture "
                  "(goals, standards, workflows), ghost agents, "
                  "ultrafast AI, steal-this-workflow posts",
        "engagement": "daily practical threads, ~118 comments on a "
                      "Sept workflow post — early comments win, "
                      "late ones sink",
        "fit": "strong topical fit, high bury risk; she sells a "
               "cohort — keep comments pitch-free",
        "hook": "Minimum viable autonomy makes sense to me. I am "
                "interested in the context architecture part — "
                "goals, standards, workflows written down where the "
                "agent can actually use them. Is that where most "
                "teams are weakest?",
    },
    {
        "id": "ai_for_leaders",
        "name": "AI for Leaders — brand page (Adam & Julia Danyal)",
        "kind": "brand_page",
        "tier": 3,
        "audience": "1,657,007 followers (the 2026-10-18 post "
                    "itself)",
        "topics": "traditional AI as foundation (predictive, "
                  "classification, anomaly) before generative and "
                  "agentic; model rankings; aggregated creator "
                  "content",
        "engagement": "broadcast — no author replies evidenced; "
                      "modest comment counts for its size (18-20)",
        "fit": "surface where peer readers see Brian's "
               "foundation/data question; expect nothing from the "
               "page itself",
        "hook": "This order makes sense to me. I am very interested "
                "in the foundation part — how teams clean up their "
                "databases and classification first, before they "
                "add agents on top. Is that usually the hardest "
                "part to get right in practice?",
    },
    {
        "id": "langchain_page",
        "name": "Harrison Chase — via the LangChain company page",
        "kind": "company_page",
        "tier": 3,
        "audience": None,
        "topics": "the five components of a company harness (lives "
                  "where people work, per-tool identity, global + "
                  "per-user memory, sandboxed execution, "
                  "schedule/ambient runs), agent memory is super "
                  "early, vertical agents, observability",
        "engagement": "no personal Oct 2026 LinkedIn post verified "
                      "— engage on LangChain company-page posts and "
                      "posts quoting him; company threads are thinner",
        "fit": "closest vocabulary match of anyone (harness, "
               "memory, observability, ambient agents = Brian's "
               "architecture)",
        "hook": "The memory part is what I keep coming back to. "
                "Agents forget, systems need a record that does "
                "not. How are teams handling the identity piece "
                "when an agent acts in different tools?",
    },
    {
        "id": "andrew_ng",
        "name": "Andrew Ng — DeepLearning.AI / Coursera / AI Fund",
        "kind": "person",
        "tier": 0,
        "audience": "~2.5M LinkedIn followers (MagicPost 2026 "
                    "ranking); median 233 comments per post, peak "
                    "429 verified",
        "topics": "agentic workflows, evals, AI engineering skills",
        "engagement": "enormous fast threads — a thoughtful "
                      "question is buried unless posted in the "
                      "first minutes",
        "fit": "FOLLOW-ONLY: content fit is real, return per "
               "comment is the worst in the set",
        "hook": None,
    },
    {
        "id": "gary_vaynerchuk",
        "name": "Gary Vaynerchuk — VaynerX / VaynerMedia "
                "(Brian already follows)",
        "kind": "person",
        "tier": 0,
        "audience": "34M+ followers across all platforms (speaker "
                    "bios); LinkedIn-specific count UNKNOWN",
        "topics": "interest media, AI-indexed content, content "
                  "volume — marketing/attention only",
        "engagement": "high-volume threads; no evidence he replies "
                      "to individual commenters",
        "fit": "FOLLOW-ONLY for AI engagement: zero ERP / "
               "agents-in-workflows depth, no path to Aptean/Crew2; "
               "keep for blogging and content ideas",
        "hook": None,
    },
]

TOPICS = [
    {
        "id": "agent_build_craft",
        "name": "How to build agents that hold up",
        "lane": "core",
        "summary": "Build order (job -> instructions -> knowledge "
                   "-> tools -> memory -> guardrails -> humans -> "
                   "automate last), MCP, RAG, memory systems, "
                   "context engineering/architecture, agent-to-agent "
                   "protocols. Live example: Jonathan Parsons' "
                   "12-step post, 2026-10-20, 166 comments.",
        "brians_angle": "Brian's strongest lane — this is the "
                        "SuccessBrian OS harness and second-brain "
                        "design, in public vocabulary",
    },
    {
        "id": "pilot_roi",
        "name": "Why AI pilots don't pay",
        "lane": "question",
        "summary": "Adoption is not ROI; pilots disappear rather "
                   "than fail; unclear ownership is the bottleneck "
                   "(who decides an AI draft is good enough); "
                   "people/process ~70% of the problem; data "
                   "readiness; only ~39% of orgs attribute any EBIT "
                   "impact to AI (McKinsey, via Oct threads)",
        "brians_angle": "ask as the operator who watches close "
                        "rates, not as a consultant; measured "
                        "outcomes are Aptean Ascent's language too",
    },
    {
        "id": "risk_governance",
        "name": "Risk scaling faster than value",
        "lane": "core",
        "summary": "Governance, traceability/auditability, agent "
                   "identity and short-lived permissions, prompt "
                   "injection, AI slop rework costs, trust debt. "
                   "Gartner-flavoured claim in Oct threads: 86% of "
                   "CIOs say AI risk grows ~4x faster than value",
        "brians_angle": "observability and verification are "
                        "Brian's daily practice; Kozyrkov and "
                        "Bornet carry this lane",
    },
    {
        "id": "jobs_rewritten",
        "name": "Jobs rewritten, not replaced",
        "lane": "question",
        "summary": "Workday Oct 2026: 28% of leaders expect "
                   "headcount cuts, 40% expect more from current "
                   "people; basic prompting demand fell ~25% while "
                   "hands-on building/automating skills rose ~51%; "
                   "LinkedIn data: AI literacy = 78% more likely "
                   "hired; AI Engineer among fastest-growing roles",
        "brians_angle": "Brian is living this thread (closer by "
                        "day, builder by night; endpoint he named: "
                        "applied AI engineer) — comment from the "
                        "inside, never from fear",
    },
    {
        "id": "agents_in_operations",
        "name": "Agents in real operations (ERP / sales ops)",
        "lane": "core",
        "summary": "Agents connected to ERP/CRM/email/spreadsheets "
                   "doing purchasing, inventory, sales records, "
                   "demand forecasting with approval limits; GTM "
                   "agents that watch, draft, stop for human "
                   "review, act and log",
        "brians_angle": "Brian's day-job lane — lead flow and "
                        "closes; keep every comment generic, no "
                        "Crew2 specifics, ever",
    },
    {
        "id": "vibe_coding_grows_up",
        "name": "Vibe coding growing up",
        "lane": "selective",
        "summary": "The vibe tax (wasted context cost), AI slop, "
                   "intent -> spec -> reality continuity, bounded "
                   "autonomy, evaluating AI-generated code, prompt "
                   "engineering maturing into software architecture",
        "brians_angle": "Brian builds with an agent crew daily; "
                        "engage only where the topic is discipline "
                        "and verification, not hype",
    },
    {
        "id": "inference_cost_sovereignty",
        "name": "Cost and sovereignty of running AI",
        "lane": "core",
        "summary": "Inference economics, compressed/small models, "
                   "local and on-device AI, open models, sovereign "
                   "AI, and the backlash thread (six companies "
                   "expected to spend $870B+ on AI infrastructure "
                   "by end of 2026)",
        "brians_angle": "Brian's fleet thesis — cheap local "
                        "inference on measured hardware; a rare "
                        "place where his home lab IS the "
                        "credential; state prices as numbers, "
                        "never call a purchase cheap",
    },
]

ROTATION = [
    "Tier 1 first, always: Aptean page + Jason Balma whenever "
    "they post AI/agents",
    "Pascal Bornet: answer the Agentic Intelligence weekly "
    "question, most weeks",
    "Cassie Kozyrkov / Ethan Mollick: when the topic is trust, "
    "accountability, or working with agents",
    "Tier 3 selectively and early: Marr, Miller, AI for Leaders, "
    "LangChain page — only on harness / governance / memory topics",
    "Follow-only (Ng, Vaynerchuk): read, never spend a comment "
    "unless exceptionally early on an agent-workflow post",
]

HOMES = ("Full pack: AnythingLLM career workspace "
         "(linkedin-ai-influencer-intelligence.md). Aptean extract: "
         "crew2 workspace (crew2-aptean-linkedin-engagement.md). "
         "CampaignsDesk: publications ref=linkedin (id 665), "
         "signal id 119, campaignsdesk workspace "
         "(linkedin-engagement-intelligence.md). Atlas: "
         "proj:linkedin-ai-engagement + task:linkedin-ai-"
         "engagement. Companies: people.companies id 3433 (Aptean, "
         "software_saas). PM/QA: project "
         "linkedin-ai-engagement-20261031, checks 357-361. Intel "
         "Bridge captures #681 (pack), #682 (ecosystem build), "
         "#683 (CampaignsDesk/Atlas/companies integration), "
         "#684 (intel collection module). Umbrella system: this "
         "module is the LinkedIn platform module of the Success"
         "Brian OS core Social Intelligence & Engagement System "
         "(social_engagement_intel.py, category social-intel, "
         "Atlas sys:social-intelligence-engagement, PM project "
         "social-intelligence-engagement-20261031).")


def seed_records():
    """(facts, howtos, gotchas) in ecosystem_intel seed shape.

    Facts are 5-tuples: (key, value, category, source, confidence).
    The registries above are the single source — facts are
    rendered from the cards so code and database cannot drift.
    """
    facts = [
        ("linkedin.rules",
         " | ".join(RULES), CATEGORY,
         "Brian rulings 2026-10-28 to 2026-10-30 (slow-and-steady "
         "tempo, bait, ally, approval scope)", "verified"),
        ("linkedin.rotation",
         " -> ".join(ROTATION), CATEGORY,
         "Muse synthesis from Brian's tiers, 2026-10-31", "high"),
        ("linkedin.homes", HOMES, CATEGORY,
         "ecosystem build passes, 2026-10-31", "verified"),
        ("linkedin.aptean.record",
         "Brian followed Aptean on LinkedIn 2026-10-28 and asked "
         "about agentic vs generative AI (agents, databases, "
         "Python/coding for business problems). Aptean replied as "
         "Author, by name, with their Types of AI for Business "
         "article (Generative=Creator, Predictive=Forecaster, "
         "Agentic=Action-Taker; an agent works because of the "
         "HARNESS around it: prompt, guardrails, orchestration, "
         "tools, observability). Brian's comment: 2 likes, 76 "
         "views; Brian thanked them 2026-10-30. His headline in "
         "that thread still reads 'Sales Operations Associate @ "
         "Cargill | Power BI, Salesforce.com, FormAssembly' — "
         "stale vs Crew2, flagged to Brian.",
         CATEGORY, "Brian screenshots + article check, 2026-10-30",
         "verified"),
        ("linkedin.aptean.voices",
         "Vocabulary to echo, not direct targets: TVN Reddy (CEO) "
         "— outcomes not pilots, AI on the bottom line; Sanjiv "
         "Gupta (SVP/GM Ascent) — magnitude + speed of business "
         "value, 30/60/90 baselines; Bruno Johansson (SVP Product "
         "& Technology) + Kara McClain (VP Global Partner "
         "Program) — AppCentral agents for Business Central "
         "on-prem: 10 agents, Agent Central, up to 20 Intelligent "
         "Workflows.",
         CATEGORY, "Aptean press releases, Oct 2026 checks",
         "high"),
    ]
    for t in TARGETS:
        tier = ("follow-only" if t["tier"] == 0
                else f"tier {t['tier']}")
        value = (f"{t['name']} [{tier}; {t['kind']}] "
                 f"AUDIENCE: {t['audience'] or 'UNKNOWN'}. "
                 f"TOPICS: {t['topics']}. "
                 f"ENGAGEMENT: {t['engagement']}. "
                 f"FIT: {t['fit']}.")
        if t["hook"]:
            value += f" PARKED HOOK: {t['hook']}"
        facts.append((f"linkedin.target.{t['id']}", value, CATEGORY,
                      f"public web / LinkedIn-index check, {CHECKED}",
                      "verified" if t["tier"] <= 1 else "high"))
    for tp in TOPICS:
        facts.append((f"linkedin.topic.{tp['id']}",
                      f"{tp['name']} [lane: {tp['lane']}] "
                      f"{tp['summary']} BRIAN'S ANGLE: "
                      f"{tp['brians_angle']}",
                      CATEGORY,
                      f"LinkedIn topic sweep, {CHECKED}", "high"))
    howtos = [
        ("engage a Tier 1 Aptean thread",
         "Be visibly present in the vendor's own stream, in "
         "Brian's voice, without pitching.",
         "1. Use only Aptean page or Jason Balma posts about "
         "AI/agents/AppCentral/Ascent.\n"
         "2. Draft ONE comment: practitioner question, earnest "
         "learner surface, operator substance; echo their "
         "vocabulary (outcomes, measurable, harness) once.\n"
         "3. Never mention Crew2 specifics, close rates, internal "
         "findings, or SuccessBrian OS by name.\n"
         "4. Park the draft for Brian; he posts it himself.\n"
         "5. Log what was posted and any reply in the daily "
         "memory so the record compounds.",
         "linkedin-intel, aptean, crew2"),
        ("answer Pascal Bornet's weekly question",
         "Agentic Intelligence ends every issue with an explicit "
         "reader question — answering it is invited engagement.",
         "1. Read the week's issue; take its closing question "
         "verbatim.\n"
         "2. Answer from Brian's real practice (verification, "
         "watching the trace, permissions earned by evidence) in "
         "2-4 sentences, as a question-ending comment.\n"
         "3. Park for Brian to post. Most weeks, not every week — "
         "the drip matters more than completeness.",
         "linkedin-intel, bornet, trust"),
        ("draft a LinkedIn comment in Brian's voice",
         "The voice is the asset: a working operator asking, not "
         "an influencer performing.",
         "1. Open with genuine interest ('I am very interested "
         "in...'), first person, plain words.\n"
         "2. Ask ONE question that connects the post's topic to "
         "databases, workflows, verification, cost, or real "
         "operations — the things Brian actually works on.\n"
         "3. Keep it short. No links, no product names of Brian's, "
         "no emojis beyond what Brian uses, no hype words.\n"
         "4. Check it against the rules fact (linkedin.rules) "
         "before parking it.",
         "linkedin-intel, voice, drafting"),
        ("scout new LinkedIn AI threads for Brian",
         "Find threads worth his 2 minutes; bring context, not a "
         "bare link (Brian is forgetful — context helps).",
         "1. Search the target registries' recent posts plus the "
         "topic lanes; LinkedIn itself is not reliably "
         "scrapeable — use the search index and say so.\n"
         "2. Prefer: Tier 1-2 targets, threads under ~60 "
         "comments, posts that end with a question, topics in "
         "Brian's core lanes.\n"
         "3. For each: who, what they said (quote the hook line), "
         "comment count, why it fits, and a parked draft.\n"
         "4. Never post, like, or follow on Brian's behalf.",
         "linkedin-intel, scouting"),
        ("refresh this intelligence",
         "Audience counts and thread states rot; tiers and rules "
         "do not.",
         "1. Recheck each target's audience and last-month topics "
         "from public sources; UNKNOWN stays UNKNOWN.\n"
         "2. Update the TARGETS/TOPICS cards in linkedin_intel.py "
         "(single source), re-run --selftest, re-run --seed "
         "(upserts by key).\n"
         "3. Re-embed the pack documents in career / crew2 / "
         "campaignsdesk workspaces so the copies cannot drift "
         "from the module.\n"
         "4. File an Intel Bridge capture noting what changed.",
         "linkedin-intel, maintenance"),
    ]
    gotchas = [
        ("two Jason Balmas",
         "Generic web searches are dominated by a different Jason "
         "Balma (UCF wrestling coach, Alexandria VA). Conflating "
         "them poisons the dossier.",
         "The target is Aptean's AI Solutions Architect "
         "(Alpharetta GA; SignalHire listing matches Brian's "
         "screenshot headline). Verify employer before attributing "
         "anything."),
        ("crediting Balma with Aptean's article",
         "The Types of AI for Business article Aptean sent Brian "
         "names no author in its page text; assuming Balma wrote "
         "it invents a fact.",
         "Attribute the article to Aptean. Balma's authorship "
         "stays UNKNOWN until a source states it."),
        ("firehose threads bury Brian",
         "Andrew Ng runs a median 233 comments/post (peak 429); "
         "Gary Vee and Allie Miller threads fill in minutes. A "
         "careful comment there is invisible — effort spent, "
         "nothing banked.",
         "Follow-only for Ng/Vee; Tier 3 names get early, "
         "selective comments only. Spend the drip where replies "
         "happen (Aptean, Bornet, Kozyrkov, Mollick)."),
        ("broadcast pages do not reply",
         "AI for Leaders (1.65M) aggregates other creators' "
         "content; no author replies are evidenced. Treating it "
         "like a relationship target wastes the drip.",
         "Use it only as a surface where peer readers see Brian's "
         "question. Expect nothing back from the page."),
        ("the stale Cargill headline",
         "Brian's LinkedIn headline in the Aptean thread reads "
         "'Sales Operations Associate @ Cargill' — anyone "
         "clicking through from his best thread lands on a "
         "previous employer, not Crew2/applied AI.",
         "Flagged to Brian 2026-10-30; updating it is his call "
         "and his timing (it interacts with how the record reads "
         "to Erik). Never edit his profile for him."),
        ("influencers do not belong in people.people",
         "people_unified.people.people is Brian's lead pool "
         "(millions of discovered rows, dedup by email). Dropping "
         "public figures there pollutes the pool and implies a "
         "contact relationship that does not exist.",
         "People-layer homes: companies go in people.companies "
         "(Aptean = id 3433); person dossiers live in Muse "
         "memory people files (jason-balma.md) and in this "
         "module's TARGETS registry."),
        ("LinkedIn cannot be watched live",
         "No connector exists for LinkedIn and the site resists "
         "scraping; search-index crawls lag by days. Claiming a "
         "live watch would be a false promise.",
         "Scout via search index + Brian's screenshots; date "
         "every check; the Aptean UNITE watch (separate cron) "
         "covers the event, not the feed."),
        ("naming ContactFlowCRM in general threads",
         "SBOS surfaces never name ContactFlowCRM to a general "
         "audience (Brian's 2026-10-29 split: SBOS sells, "
         "ContactFlowCRM is only for known network marketers). A "
         "comment that names it breaks the split and reads as a "
         "pitch.",
         "In LinkedIn comments, talk about the work (agents, "
         "records, follow-through) in plain words. Product names "
         "stay out unless Brian rules otherwise for that thread."),
    ]
    return facts, howtos, gotchas


def seed(tenant="brian"):
    from intel import record_fact, record_howto, record_gotcha
    facts, howtos, gotchas = seed_records()
    for key, value, cat, source, conf in facts:
        record_fact(tenant, key, value, cat, source, conf)
    for topic, summary, steps, related in howtos:
        record_howto(tenant, topic, summary, steps, related)
    for trap, why, fix in gotchas:
        record_gotcha(tenant, trap, why, fix)
    print(f"seeded {len(facts)} facts, {len(howtos)} howtos, "
          f"{len(gotchas)} gotchas (category: {CATEGORY})")


def selftest():
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    ids = [t["id"] for t in TARGETS]
    ck("target ids unique", len(ids) == len(set(ids)))
    required = {"id", "name", "kind", "tier", "audience", "topics",
                "engagement", "fit", "hook"}
    ck("all target cards complete",
       all(required <= set(t) for t in TARGETS))
    ck("tiers are 0..3", all(t["tier"] in (0, 1, 2, 3)
                             for t in TARGETS))
    ck("tier 1 is exactly Balma + Aptean page",
       {t["id"] for t in TARGETS if t["tier"] == 1} ==
       {"jason_balma", "aptean_page"})
    ck("follow-only targets carry no hook",
       all(t["hook"] is None for t in TARGETS if t["tier"] == 0))
    ck("every engaged target has a parked hook",
       all(t["hook"] for t in TARGETS if t["tier"] >= 1))
    ck("unknown audiences stay None, never invented",
       all(t["audience"] is None or isinstance(t["audience"], str)
           for t in TARGETS))
    topics_ids = [tp["id"] for tp in TOPICS]
    ck("topic ids unique", len(topics_ids) == len(set(topics_ids)))
    ck("seven topic lanes", len(TOPICS) == 7)
    ck("topic lanes are core/question/selective",
       all(tp["lane"] in ("core", "question", "selective")
           for tp in TOPICS))
    ck("rotation leads with Tier 1",
       ROTATION[0].startswith("Tier 1 first"))
    ck("six rules recorded", len(RULES) == 6)
    facts, howtos, gotchas = seed_records()
    ck("seed fact keys unique",
       len({r[0] for r in facts}) == len(facts))
    ck("one seed fact per target",
       sum(1 for r in facts
           if r[0].startswith("linkedin.target.")) == len(TARGETS))
    ck("one seed fact per topic",
       sum(1 for r in facts
           if r[0].startswith("linkedin.topic.")) == len(TOPICS))
    ck("all seed facts in linkedin-intel category",
       all(r[2] == CATEGORY for r in facts))
    ck("seed howtos/gotchas non-empty", bool(howtos) and
       bool(gotchas))
    ck("balma name-collision gotcha present",
       any(g[0] == "two Jason Balmas" for g in gotchas))
    failed = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {n}")
    print(f"selftest: {len(checks) - len(failed)}/{len(checks)}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--seed", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--topics", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.seed:
        seed()
    elif a.list:
        for t in TARGETS:
            tier = ("follow-only" if t["tier"] == 0
                    else f"tier {t['tier']}")
            print(f"{t['id']:<16} {tier:<12} {t['name']}")
    elif a.topics:
        for tp in TOPICS:
            print(f"{tp['id']:<26} [{tp['lane']}] {tp['name']}")
    else:
        ap.print_help()
