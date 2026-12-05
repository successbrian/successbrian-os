# Blog Specialist Agent — Implementation Notes

## Status (July 5, 2026)
- Architecture defined in content-funnel skill
- Formerly running on Gamma (100.93.63.98, offline)
- Needs migration to Alpha
- 8 content creator models exist with 0 training examples
- Full content calendar in AnythingLLM: SBOS_AGENT_ARCHITECTURE.md

## Strategy Documents (AnythingLLM)
- collector/hotdir/workspace-files/SBOS_AGENT_ARCHITECTURE.md — Full content calendar, MunchEye integration, JV outreach
- collector/hotdir/workspace-files/knowledge/strategy.md — HashrateHarbor blog strategy
- collector/hotdir/workspace-files/knowledge/crypto-streemz-bridge.md — CryptoStreemz bridge

## Integration Points
- MunchEye: Launch reviews feed into content calendar (Sunday 2pm deadline)
- Affiliate: affiliate-launch-intelligence skill provides vendor-vetted launches
- Systeme.io: Content to Systeme.io followup pipeline via API
- Night shift: 2am content research, 3am brainstorm/vet, 4am draft, 5am handoff
- Follows standard agent-architecture pattern

## Content Rules (from Brian)
- One article at a time — present ONE winner, not 10 ideas
- Product first — Got Backup content leads with the product
- 28 pieces/week: 14 Substack + 14 Medium teasers
- Brian's voice — models need seed content to learn his style

## Build Queue
1. Extract conversations from Gamma agent (when online)
2. Create Hermes profile at ~/.hermes/profiles/blog-specialist
3. Build night shift crons (see agent-architecture skill)
4. Build 8am dream cycle
5. Integrate with status check-in
6. Seed content creator models with Brian's past articles
