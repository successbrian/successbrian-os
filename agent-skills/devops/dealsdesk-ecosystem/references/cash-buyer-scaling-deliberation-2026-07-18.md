# Cash Buyer Pipeline Scaling — DealsDesk Deliberation (Jul 18, 2026)

## Task
Deliberate on: "Deal flow improvement - how to scale from 11 cash buyers to 50+ and increase deal velocity 3x."

## Persona
DealsDesk (Marketplace Grading Engine) — Analytical, data-driven, verification-first. Buy Score formula is north star. eBay Browse API production key active. Cash buyer network = distribution channel. Snipe alerts = speed advantage.

## Position
Scale from 11 → 50+ cash buyers and 3× velocity by systematizing three bottlenecks verified by Buy Score data:
1. Craigslist monoculture (99.9% of 34K listings) creates single-source risk and limits deal diversity
2. Grading backlog growing (+26/cycle) means Buy Scores aren't computed fast enough to feed snipe alerts
3. Cash buyer pipeline has no CRM automation — 11 buyers found manually with no outreach sequence, no deal matching logic, no velocity tracking

**Confidence: HIGH** — Buy Score formula validated, eBay Browse API production key active, 25/25 NULL prices resolved proving price verification works, snipe alerts firing to Telegram proving speed advantage, 11 cash buyers confirmed as distribution channel.

## Three Specific Actions with Owners

### Action 1 — Diversify sourcing beyond 99.9% Craigslist (Owner: DealsDesk / altair)
- Reactivate eBay Browse API feed (was 5xx errors Jul 6 — verify if resolved; if not, switch to eBay Finding API fallback)
- Add Facebook Marketplace scraper (Playwright) for local bulk lots — high liquidity, low competition
- Add GovDeals / GovPlanet / Municibid for government surplus (enterprise gear, high liquidity multiplier in Buy Score)
- **Target:** 4+ active sources by Day 7, <60% Craigslist share by Day 30

### Action 2 — Eliminate grading backlog to unlock snipe alert velocity (Owner: DealsDesk)
- Current: grading worker at --max-concurrent 3, backlog growing +26/cycle
- Fix: horizontal scale grading worker to 8 concurrent (PostgreSQL connection pool allows), add Redis queue for grading jobs, priority-queue Steal/Insane tier items first
- Deploy "fast path" grading: Buy Score fast-path for items with eBay median + condition confirmed → snipe alert in <60s
- **Target:** grading throughput ≥ intake rate by Day 3; snipe alert → cash buyer ping <90s p95 by Day 14

### Action 3 — Automate cash buyer pipeline from CRM to close (Owner: DealsDesk / meghan-gamma)
- Build deal-matching engine: Buy Score ≥ 1.3 + liquidity ≥ 0.7 → auto-match to buyer criteria (RAM type, form factor, budget, geography)
- Implement outreach sequence in dealsdeskcrm: SMS → email → call → voicemail drop (himalaya + Twilio, creds in .dealsdesk.env)
- Track per-buyer metrics: response rate, close rate, avg days-to-close, repeat purchase rate
- **Target:** 50+ qualified cash buyers in CRM by Day 30; 3× deals/week closed by Day 45

## Metrics to Track (Weekly Dashboard)

| Metric | Current Baseline | 30-Day Target | 90-Day Target |
|--------|------------------|---------------|---------------|
| Active marketplace sources | 1 (Craigslist 99.9%) | 4 | 6 |
| Grading throughput (items/hr) | ~400 | ≥1,200 | ≥3,000 |
| Snipe alert → buyer ping latency (p95) | ~5 min (est.) | <90 sec | <30 sec |
| Qualified cash buyers in CRM | 11 | 50 | 150 |
| Deals closed / week | ~2-3 (est.) | 9 | 25 |
| Avg days-to-flip | unknown (track) | ≤14 | ≤7 |
| Buy Score grade accuracy vs actual sold | untracked | ≥85% | ≥90% |
| Revenue / deal (avg profit) | unknown (track) | ≥$150 | ≥$300 |

## Verification Needed
- altair: confirm eBay Browse API 5xx resolved; provision Redis queue + 8-worker grading scale
- meghan-gamma: approve outreach templates; provision Twilio/himalaya creds in .dealsdesk.env
- DealsDesk: deploy fast-path grading + buyer matching engine in canonical `/home/dealsdesk/` repo

## Supporting Evidence
- Live state (Jul 13): 34,259 total listings, 33,324 evaluated (96.7%), 935 pending
- Source mix: craigslist 34,226 (99.9%), eBay 26, manual 7
- Grading worker backlog growing +26/cycle (Jul 6 status)
- 11 cash buyers in dealsdeskcrm table (Jul 11 CRM docs)
- Buy Score formula: eBay Median Sold / Asking Price × Condition × Liquidity
- eBay Browse API production key active (per agent_personas.py)
- 25/25 NULL prices resolved (per agent_personas.py)
- Snipe alerts firing to Telegram (per agent_personas.py)