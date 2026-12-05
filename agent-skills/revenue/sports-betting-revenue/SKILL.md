---
name: sports-betting-revenue
description: Use when researching sports betting as a revenue stream.
category: revenue
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Sports Betting Revenue Stream

Research, plan, and operationalize sports betting as a revenue stream for Brian's ecosystem. Covers affiliate marketing, matched betting/arbitrage, content monetization, legal compliance, and agent automation.

## ⛔ DECISION: REJECTED (Brian, ~Aug 2026)

Brian decided AGAINST sports betting. Do NOT re-propose it or continue research on it.

Reason (Brian's intent, paraphrased): once he gets "on the radar of making money," sportsbooks aggressively limit/ban winning arbitrage and matched bettors. "I don't need that headache."

This is a durable decision rule for Brian across ALL income streams: **he rejects any stream where the counterparty (sportsbook, casino, exchange / market maker) can cut him off for being consistently profitable.** Options premium selling (wheel / covered calls / PMCC) does NOT carry this risk — that was the pivot.

The rejection note was supposed to land in the AnythingLLM "Personal Finance" workspace (workspace id 10 in `/home/successbrian/anything-llm/storage/anythingllm.db`), but it may not have been written — verify before assuming it's there.

**Pivot after rejection:** AMD options trading as recurring residual income — wheel strategy (covered calls + cash-secured puts), PMCC / diagonal spreads. Logged as research idea #102 ("AMD stock trajectory & options income strategies") in `public.deep_research_ideas` (ecosystem_central), Aug 26 2026. Full decision trail + where Brian's income decisions live: see `references/income-idea-decision-map.md`.

## Quick Reference

| Area | Key Finding | Action |
|---|---|---|
| Legal (MN) | NOT legal (Aug 2026), ~12 holdout states | Position now; capitalize on legalization day-1 promos |
| Affiliates | FanDuel/DraftKings: $50-200 CPA + 25-35% rev share | Register at all programs; build SEO content |
| Arbitrage | $800-2,300/mo Month 1 with $5K bankroll | OddsJam + RebelBetting tools; expect account limits |
| Content | YT sports CPM $15-40; newsletter $50K+ at scale | SEO + YT picks + email funnel |
| Agent | Odds API + arb detection + pick tracking + affiliate routing | Build module-by-module; start with Telegram alerts |

## Research Methodology

When researching sports betting topics:

1. **Prefer Wikipedia via browser** — The web_search tool struggles with gambling-adjacent queries (returns irrelevant sports news). Wikipedia is reliable and accessible for legal/regulatory data.

2. **Use browser_console JavaScript** to extract structured data from Wikipedia pages:
   - `Array.from(document.querySelectorAll('table.wikitable tr')).map(...)` for state-by-state tables
   - `document.querySelector('#section-id')?.closest('section')?.innerText?.substring(...)` for section content
   - `Array.from(document.querySelectorAll('h2, h3')).map(h => h.innerText.trim())` for page structure

3. **Affiliate program details** are typically behind login walls. BetMGM Partners (betmgmpartners.com) loads publicly but shows limited info. Assume industry-standard rates and verify via direct registration.

4. **For odds API/data feed research**: The Odds API (the-odds-api.com) is the industry standard. Free tier available for testing.

5. **Legal status verification**: Wikipedia state table is the most accessible source. Cross-reference with state government sites for bills in progress.

## Agent Architecture

When building a Sports Betting Agent for the ecosystem:

### Core Modules
- **Odds Aggregation**: The Odds API → real-time odds from 10+ sportsbooks
- **Arbitrage Detection**: Continuous scanning, profit calculation, alerting
- **Pick Tracking**: Log picks with odds/stake/result; calculate ROI, CLV, Sharpe ratio
- **Affiliate Routing**: State-aware link routing, promo freshness monitoring
- **Content Pipeline**: Automated pick write-ups, line movement → content triggers
- **Bankroll Management**: Kelly criterion sizing, multi-sportsbook balance monitoring

### Integration Points
- Telegram alerts (picks, arbs, line moves)
- n8n workflows (scheduled content, monitoring)
- Revenue tracking (ecosystem dashboard)
- Cross-agent: could feed leads to content/social agents

### Key APIs
- The Odds API: $99-999/mo, odds from global sportsbooks
- OddsJam: $100-500/mo, arb scanner + +EV finder
- Income Access / NetRefer: Affiliate network APIs

## Pitfalls

- **Do NOT rely on web_search for gambling queries** — the backend consistently returns irrelevant results (generic sports news sites). Use browser navigation to known sources or Wikipedia instead.
- **Many betting sites block Cloudflare** — legalsportsreport.com, actionnetwork.com, and others have aggressive bot detection. Wikipedia and sportsbook partner sites are more accessible.
- **SearXNG is search-only** — web_extract will fail with "SearXNG is a search-only backend" error. Use browser for content extraction instead.
- **Minnesota is NOT legal** — don't assume it is. Always verify current status via Wikipedia state table before planning MN-specific operations. Personal betting requires physical presence in a legal state.
- **Affiliate rates shown are estimates** — actual CPA/rev share varies by state, season, and individual negotiation with affiliate managers. Register and negotiate to get real numbers.
- **Account limiting is real** — sportsbooks aggressively limit winning arbitrage bettors. Plan for account lifecycle management across states.

## Reference Files

- `references/research-report-2026-08.md` — Full research report with detailed breakdowns for all six areas (affiliate programs, arbitrage betting, content monetization, legal status, agent architecture, revenue projections)
