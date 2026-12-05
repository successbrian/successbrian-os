# Competitive analysis — AI advisory board / executive team / agent landscape (2026-09-17)

Verified via MunchEye + GitHub API (curl) + live product sites. web_search backend was unreliable
this session; the reliable path is GitHub API via curl + browser_navigate to product sites.

## The market splits into two silos — nobody bridges them

### Silo 1 — Execution ("AI employees") — the commercial winner
Lindy.ai ("AI Teammate"), Agent.so, Manus, Relevance AI, Gumloop, CrewAI, Forethought.
They DO tasks: own integrations, run scheduled work, produce artifacts, measure ROI in work done.
BUT they are "configure a workflow" tools — no advisory, no personality, no preference learning, no board.

### Silo 2 — Advisory ("AI board of directors") — weak, no commercial winner
Mostly open-source + a few JV pitches:
- OpenExecutive (SenteLabsAI, 4,850⭐) — virtual exec team, 8 specialist agents, real execution.
- coco (coco-research, 259⭐) — turns Claude Code/Cursor/Codex into an engineering dept; "routed advisory board," hybrid.
- theboardroom (kevinmhorvath, 3⭐) — 5 C-suite personas → Go/No-Go memos. Advisory-only.
- 5-persona-advisory-board (122⭐) — decision stress-testing. Advisory-only.
- become-ceo (wanikua, 60⭐) — 7-agent exec team on Discord, Clawdbot. Execution.
- mindcraft (3⭐), relay (orionfold, 10⭐, "AI Business OS"), Multica-Ops (11⭐), Directive (73⭐),
  ExecutiveSuite (2⭐), Managing Director (5⭐), AI Local Executive Team (10⭐), The Council AI (1⭐).
~62% of open-source "board" repos are advisory-only (deliberation/memo). Only ~3/10 actually execute.
Frameworks underneath: CrewAI (58k⭐), AutoGen (61k⭐), LangGraph (41k⭐) — the engines, not the product.

### ClickStaff (Initiative #31 benchmark) — appears DEAD
clickstaff.ai and clickstaff.com both land on a "Get This Domain" parking page. Dead or rebranded;
the product as "ClickStaff AI" is not reachable.

## JV / MunchEye
80% execution, 20% advisory, $37–$497. Examples: Chirps (support agents), AI Agency Engine,
Social Beaver, AIAgentic, AI AutoBots Pro, AI Repurposer, BuzzFarmAI, SkyNetAI, LeadsGorilla APEX.
No product combines advisory + execution.

## THE GAP (the opening)
Nobody combines: advisory (what should I do?) + execution (do it for me) + data-grounding (your actual
numbers) + learning (your evolving preferences). That is Brian's lane — confirmed empty.

## Why we can win
1. The HARD half is already built: DealsDesk is a working execution module; Lyra + Kilo Code GENERATES
   full agents from a spec. Market products CONFIGURE workflows; we GENERATE agents — a level above.
2. The recipe library compounds: every module makes the next faster (moat the stateless boards lack).
3. The advisory board adds what theirs lack: data-grounded + preference-learning + terminates in builds.
