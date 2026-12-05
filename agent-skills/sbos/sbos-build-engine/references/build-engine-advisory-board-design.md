# SBOS Build Engine + Advisory Board — Design (2026-09-17)

Design for the "build engine" (prompt -> module) + advisory board. Developed in a full session with
Brian; supersedes any earlier thinner design. The engine is NOT code — it's Lyra + a procedure +
a recipe library.

## Value thesis (Brian, hard)
"Impressive once" = assistance (a consumed answer; the user still does the work). "Moving the dial
daily" = leverage (a reusable tool that runs 24/7, produces ongoing results, and is honed daily).
The build engine is the converter: advice -> module_spec -> Lyra+Kilo Code build -> reusable tool ->
24/7 results -> user hones daily -> recipe library absorbs it -> compounding. The board's metric is
BUILDS SHIPPED THAT PRODUCE ONGOING RESULTS, not advice given.

## Three-tier architecture
- **Altair** = translator/guide/PM for the NON-TECHNICAL user (entrepreneur/owner/coach/influencer
  who can't code or vibe-code). Plain-language interview -> module_spec -> plain-language results.
  The only interface the user touches. The clarification loop is the CORE UX, not an edge case.
- **Lyra** = build ORCHESTRATOR (a real Hermes agent). Reads the spec, plans Kilo Code steps/prompts,
  waits, reviews output, QAs it, re-prompts Kilo Code until it passes. Does NOT write code itself.
- **Kilo Code** = the code generator.

## Module spec (heterogeneous)
Core (always): id, name, purpose, inputs, outputs, sbos_integration.
Optional capability blocks (may or may not be present): agent (full/worker/none + ai), database
(own DB/schema/table-on-main), cron, dashboard (own/widgets/none), anythingllm (own/shared/none),
marketing (campaigns), content_social (stream), email_outreach (to leads).

Reference implementations: **DealsDesk + Oliabo-Lead** — full agents with ~10 subsystems each
(grading engine, price tracking, financial loop, vendor discovery, model routing, comms, monitoring,
procurement). Phase 0 of the build = reverse-engineer module_spec from these, not invent it thin.

## Recipe library (the moat)
The engine = Lyra + a PROCEDURE (build loop: research -> plan -> prompt -> review -> QA -> wire ->
dashboard -> store-back -> refine) + a RECIPE LIBRARY (how to build each capability block: a cron, a
dashboard widget, a DB schema, a scraper, an email pipeline, an agent, an AnythingLLM workspace, a
GitHub repo, a campaign). These are the PUBLIC "recipe" (ship in successbrian-os); the modules Lyra
produces are the PRIVATE "restaurant-specific" code (paid). Lyra already has memory, second-brain,
GitHub, web search, integrations — it just needs the procedure + recipes authored as skills/knowledge.

## Advisory board
- Roster: CRO/CMO/CTO core, COO/CFO optional — checkbox plugins, ONCE A DAY (not 24/7).
- Each advisor = firm personality CORE + bendable EDGES. Core (role/values/style) fixed; edges
  (tone/emphasis) bend with consistent feedback. Maps to fact-vs-opinion: core = stable fact (no
  expiry), edges = volatile opinion (short expiry, re-verified).
- Domain LENS: reads daily Altair conversations through its lens (CRO=money signals, CMO=channel,
  CTO=tooling) and extracts domain preferences ("hates cold outreach", "TikTok not YouTube").
- Preference STORE: extracted prefs stored with confidence; repetition hardens, one-offs stay
  tentative/bendable. Reuses decay + review machinery.
- Daily loop: overnight processes -> morning event digest -> each advisor reads (digest + prefs +
  plan + yesterday's recs) -> report + 1-3 recs -> Altair consolidated brief -> user reacts (the
  reaction IS the preference signal) -> agreed recs -> module_spec -> Lyra builds -> metrics feed
  tomorrow.
- Data access: READ second brain + all chat sessions + ecosystem data; WRITE own report + preference
  store; into the plan VIA Altair.

## The board = a systematic rudder (Brian's analogy)
Every business drifts off course. The board is a daily RUDDER, not a quarterly boardroom:
- DETECT the biggest veer that day (one primary issue, not everything)
- OVER-GENERATE a wide array of advice (options, not a decree)
- UNDER-COMMIT: Altair applies the 90% gate and executes 1-2 fixes
- PERSIST (same advice recurs = veer bigger than one fix -> escalate) or ADAPT (new advice = new veer)
- COMPOUND: 1-2 fixes/day = 30-60/month = ship righted
Control-theory: small frequent corrections beat big rare swings; never let drift compound into a wreck.

## Board proposes, Altair disposes (validated 2026-09-17)
The board = BREADTH (wide array, some junk — fine); Altair = DEPTH + judgment (the full cross-domain
context, known pitfalls, standing rules the board's narrow lens lacks). The 90% gate forces every rec
through Altair's deeper knowledge. Validated live: CRO said "sell the STEAL deals" (junk — DealsDesk
grading unperfected, market_value 2-3x inflated, which the CRO didn't know); Altair held it. Don't
over-invest in perfect board members — invest in feeding Altair the accumulated context + the gate.

## The 90% "go go go" directive
Altair scores each recommendation 0-100% agreement; >=90% -> "go go go" (auto-execute); <90% -> HOLD
(verify or ask). Net effect: SAFE INTERNAL moves auto-execute (redirect fleet work); RISKY EXTERNAL +
UNVERIFIED moves hold (post/publish/outreach; unverified data). Fix for "board rarely auto-moves
revenue": pre-verify held moves (spot-check deals, draft content) BEFORE asking, so the user's
decision is a one-word "yes", not a research project.

## The loop is the product (validated 2026-09-17)
The FIRST answer is a byproduct; the FEEDBACK LOOP is the moat. Altair's hold carries the REASON ->
each member metabolizes it differently (CRO stopped trusting the inflated label + asked for comp data;
CMO stopped conflating "found" with "ready"; CTO locked onto what clears the bar). learn + adapt +
request = calibration to THIS business's landmines. A stateless board app can't do this — no memory
of the hold, no "next time".

## Data-driven advisors (not dogmatic)
Firm VALUE (e.g. CTO = "fix root causes, don't babysit symptoms") is constant; the RECOMMENDATION
changes with the data. Stable -> "cut monitoring, build"; recurring breakage -> "fix the root cause",
NOT "more monitoring" (watching the symptom fail more precisely). Same principle, different data.

## Competitive landscape (verified 2026-09-17 via MunchEye + GitHub API + product sites)
Market splits into two silos, no one bridges: EXECUTION ("AI employees" — Lindy, Agent.so, Manus,
Relevance AI, Gumloop, CrewAI; configure workflows, no advisory/personality/pref-learning) vs
ADVISORY (open-source "AI board" — OpenExecutive, theboardroom, 5-persona-board; stateless
deliberation, no data/execution/memory; no commercial winner). JV/MunchEye: 80% execution, 20%
advisory, $37-497, all siloed. ClickStaff.ai appears DEAD (domain parked). THE GAP = advisory +
execution + data-grounding + preference-learning in one system — empty lane.

## Dogfood plan
First build = SEO keyword-research module through the engine (data layer: SearXNG autocomplete +
People Also Ask + related searches -> proxy difficulty -> seo_keyword_targets). Full plan at
`~/.hermes/plans/2026-09-17_013500-seo-build-engine-dogfood.md`. Competitive detail at
`~/memory/advisory-board-research.md`. Architecture at `~/memory/altair-two-box-architecture.md`.
