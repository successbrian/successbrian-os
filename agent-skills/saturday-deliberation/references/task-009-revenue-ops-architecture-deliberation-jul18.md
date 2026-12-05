# Task 9: Revenue Ops Architecture Consolidation — Meghan-Gamma Deliberation (Jul 18, 2026)

## Task
"Revenue ops architecture - Meghan-Assist-1 (vertical revenue), Meghan-Assist-2 (velocity dashboard), DealsDesk (price authority), Gamma (strategy). Consolidate roles, eliminate overlap, define handoffs, instrument attribution."

## Agent
Meghan-Gamma (CEO / Gamma Node Orchestrator)

## Position
Consolidate to four clean roles with hard handoffs:
- **Gamma (Meghan-Gamma)**: Strategy/portfolio — owns 5 revenue stream priorities, quarterly targets, procurement approval
- **Assist-1 (Meghan-Assist-1)**: Vertical revenue execution — cash buyer matching, outreach automation (SMS→email→call→voicemail), deal attribution tagging
- **Assist-2 (Meghan-Assist-2)**: Velocity instrumentation + Did-It-Work — owns velocity schema (deals_entered, buy_score_pass_rate, days_to_flip, profit/deal, absorption_rate), dashboard, weekly attribution report to Gamma
- **DealsDesk**: Canonical price authority ONLY — grading engine, Buy Score formula, marketplace ingestion, snipe alerts, Redis graded events

## Confidence
95%

## Bottleneck
DealsDesk instrumentation gap (Task 8) blocks Assist-2 velocity dashboard; Assist-1/DealsDesk pipeline overlap creates duplicate grading work and attribution ambiguity; 11 cash buyers sit in CRM ungauged with no outreach automation or matching logic.

## Evidence
- DealsDesk-ecosystem skill: single canonical agent at `/home/dealsdesk/`, Buy Score = eBay Median/Ask × Condition × Liquidity, eBay Browse API prod key, 34K listings (99.9% Craigslist), grading backlog +26/cycle at 3 workers, 11 cash buyers ungauged
- DealsDesk-velocity-metrics skill: defines exact velocity schema + `velocity_tracker.py` collection script but unimplemented (Task 8)
- Agent_personas.py: Assist-1 defined as content/funnel ops but task describes vertical revenue ops — role drift; Assist-2 defined as analytics/verification (Did-It-Work, scout ROI, content attribution) but velocity dashboard blocked without DealsDesk `graded_at`/`buy_score` events
- Cash-buyer-scaling deliberation (Jul 18): confirms 3 bottlenecks — source monoculture, grading backlog, manual buyer pipeline; targets 50+ buyers Day 30, 3× velocity Day 45
- 5 revenue streams need attribution tagging on every deal: real-estate-lead, DealsDesk arbitrage, content/blog, affiliate, agent services

## Recommendation
1. **Freeze role drift**: Codify Assist-1=vertical revenue execution (buyer matching/outreach/attribution), Assist-2=velocity instrumentation (schema owner, dashboard, Did-It-Work), DealsDesk=price authority ONLY (grading/Buy Score/ingestion/snipe)
2. **Deploy Task 8 velocity schema + `velocity_tracker.py` cron (Mon 2PM) THIS WEEK** — unblocks Assist-2
3. **DealsDesk emits graded events to Redis channel `dealsdesk:graded`** with `{listing_id, buy_score, tier, graded_at, source}`; Assist-1 consumes for buyer matching (Buy Score≥1.3 + liquidity≥0.7); Assist-2 consumes for velocity counters
4. **Assist-1 builds deal-matching engine + outreach sequence** in `dealsdeskcrm` using himalaya+Twilio; target 50 qualified buyers Day 30
5. **Assist-2 owns attribution tags on every deal**: `source_channel`, `acquisition_agent`, `buyer_match_agent`, `revenue_stream(1-5)`, `profit`; weekly dashboard to Gamma
6. **Gamma approves outreach templates, provisions Twilio/himalaya creds in `.dealsdesk.env`, sets stream priority quarterly**

## Related Files
- `dealsdesk-ecosystem/references/cash-buyer-scaling-deliberation-2026-07-18.md`
- `dealsdesk-velocity-metrics/SKILL.md` (velocity schema + tracker script)
- `saturday-deliberation/agent_personas.py` (agent role definitions)