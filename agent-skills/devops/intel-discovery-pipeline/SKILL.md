---
name: intel-discovery-pipeline
title: Intel Discovery Pipeline - Automated Monitoring & Briefing
description: Auto intel monitoring, daily eval, weekly briefs.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Intel Discovery Pipeline

## When to Use
- Building automated intelligence monitoring for any domain (DeFi, AI hardware, crypto, etc.)
- Need daily/weekly structured briefings from noisy sources
- Want to track entities (companies, people, protocols) and their relationships
- Need to measure if captured intel moves the bar on outcomes

## Architecture Overview

```
Sources (68+) -> Scraper (hourly) -> intel_items (scored) -> Evaluation (daily)
                                                                    |
                              Brief (weekly) <- Saturday Generator <--
```

## Database Schema (8 Tables)

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| intel_sources | Monitoring targets | name, source_type, url, config, credibility_score, fetch_interval_minutes |
| intel_entities | Players to track | name, entity_type, aliases, social_handles, influence_score, tags |
| intel_entity_relations | Network graph | source_entity_id, target_entity_id, relation_type, strength |
| intel_items | Captured intel | url_hash, title, content, summary, relevance_score, priority_score, entity_names |
| intel_search_phrases | Discovery phrases | phrase, source_id, success_rate |
| intel_daily_evaluation | Progress tracking | items_captured, bar_moved, bottlenecks_identified, opportunities_identified |
| intel_saturday_brief | Weekly report | bar_movers, cost_savers, perf_gainers, competitor_moves, risks |
| intel_delivery_log | Content delivery | content_type, channel, status, read_at |

## Source Types & Configuration

### RSS/Newsletters (23 sources)
```json
{
  "source_type": "rss",
  "url": "https://defialpha.substack.com/feed",
  "config": {"keywords": ["strategy", "yield", "leverage"]},
  "credibility_score": 85,
  "fetch_interval_minutes": 120
}
```

### GitHub Atom Feeds (5 sources)
```json
{
  "source_type": "github",
  "url": "https://github.com/intel-analytics/ipex-llm/commits/main.atom",
  "config": {"repos": ["intel-analytics/ipex-llm"], "events": ["commits", "releases"]},
  "credibility_score": 95,
  "fetch_interval_minutes": 60
}
```

### Governance Forums (3 sources)
```json
{
  "source_type": "forum",
  "url": "https://forum.makerdao.com/latest.rss?ascending=true",
  "config": {"keywords": ["collateral", "risk", "RWA"]},
  "credibility_score": 90,
  "fetch_interval_minutes": 120
}
```

### Discord (7 sources - requires bot token)
```json
{
  "source_type": "discord",
  "url": "https://discord.gg/defi-alpha",
  "config": {"server": "defi-alpha", "channels": ["strategies", "yield-farming"]},
  "credibility_score": 85,
  "fetch_interval_minutes": 60
}
```

## Entity Extraction & Scoring

### Entity Keywords (auto-extracted)
```python
ENTITY_KEYWORDS = {
    'Aave': ['aave'], 'MakerDAO': ['maker', 'dai', 'spark'],
    'Morpho': ['morpho'], 'Lido': ['lido', 'steth'],
    'Hyperliquid': ['hyperliquid', 'perp'], 'Ethena': ['ethena', 'susde', 'usde'],
    'BUIDL': ['buidl'], 'Intel': ['intel', 'arc', 'xe'],
    'NVIDIA': ['nvidia', 'cuda'], 'AMD': ['amd', 'rocm'],
}
```

### Priority Scoring (0-100)
```python
HIGH_VALUE_TERMS = [
    'buidl', 'usds', 'recursive', 'leverage', 'loop', 'delta neutral',
    'funding rate', 'concentrated liquidity', 'alpha', 'arbitrage',
    'collateral factor', 'borrow rate', 'new pool', 'vault', 'strategy'
]
# Each match +10, hardware terms +5, DeFi protocol mentions +5
```

## Cron Jobs

| Job | Schedule | Script |
|-----|----------|--------|
| intel-scraper-hourly | 0 * * * * | intel_scraper.py |
| intel-daily-eval | 0 2 * * * | intel_daily_eval.py |

## Scripts

### intel_scraper.py (hourly)
- Fetches RSS, GitHub Atom, Forum RSS
- Extracts entities, scores priority
- Inserts/upserts into intel_items
- Logs stats to intel_scraper_stats

### intel_daily_eval.py (daily 2 AM)
- Aggregates 24h stats (items, high-priority, categories, entities)
- Writes intel_daily_evaluation
- Generates intel_saturday_brief on Saturdays
- Categorizes items: bar_movers, cost_savers, perf_gainers, competitor_moves, risks, etc.

## Saturday Brief Sections

| Section | Threshold | Purpose |
|---------|-----------|---------|
| bar_movers | score >= 45 + strategy keywords | Actionable alpha that moves outcomes |
| cost_savers | cost/efficiency keywords | Cheaper infra, lower fees |
| perf_gainers | speed/throughput keywords | Faster inference, lower latency |
| system_improvements | upgrade/optimization keywords | Infra upgrades |
| competitor_moves | major protocol entities | What others are building |
| brian_insights | internal stack keywords | Our stack discoveries |
| emerging_tech | new/launch/zk/restaking | New tech |
| risks | hack/depeg/regulatory | Threats |

## Key Patterns Learned

### 1. Filter by TVL for Real Yields
```sql
WHERE apy > 3 AND tvl > 50 AND stablecoin = true AND ilRisk = 'no'
```

### 2. BUIDL Collateral Chain
```
BUIDL (3.6% yield) -> backs USDS (Spark) -> collateral on Aave/Morpho/Fluid
-> borrow ETH/SOL -> deploy into 8-12%/mo strategies
```

### 3. Recursive Leverage on BUIDL/USDS = Not Viable
- KYC-gated (whitelist only)
- USDS collateral factor ~75-80% -> negative carry on loops
- Liquidation cascade risk, gas costs eat yield

### 4. 15%/mo on Blue Chips = Not Sustainable Without:
- Leverage (liquidation risk)
- Points speculation (may be worthless)
- New protocol emissions (temporary)
- Active daily management

## Files in This Skill

| File | Purpose |
|------|---------|
| scripts/intel_scraper.py | Hourly RSS/GitHub/Forum scraper |
| scripts/intel_daily_eval.py | Daily evaluation + Saturday brief generator |
| references/schema.sql | Complete CREATE TABLE statements |
| references/entity_keywords.json | Entity extraction keywords |
| references/high_value_terms.json | Priority scoring terms |
| references/source_configs.json | 68 source configurations |
| references/saturday_brief_logic.md | Categorization logic details |
| references/daily-knowledge-gatherer.md | Daily knowledge gatherer pattern for 01:00 collection |

## Pitfalls & Gotchas

| Issue | Solution |
|-------|----------|
| GitHub Atom feeds timeout | Use proxy/VPN or increase timeout to 60s |
| Discord needs bot token | Add token to env, implement Discord API client |
| Priority scoring too high | Lower thresholds (45 for bar_movers) |
| Entity extraction misses terms | Expand ENTITY_KEYWORDS with synonyms |
| Duplicate URLs | Use url_hash (SHA256) unique constraint |
| Scraper stats permission | Grant DELETE/TRUNCATE on stats table to memory_writer |

## Maintenance

| Task | Frequency |
|------|-----------|
| Review priority thresholds | Weekly |
| Add new entity keywords | As discovered |
| Prune dead sources | Monthly |
| Review Saturday brief quality | Weekly |
| Update source credibility scores | Monthly |

## Related Skills
- deep-research-methodology (research workflow)
- ecosystem-monitoring (health checks)
- defi-yield-research (yield analysis patterns)
- crypto-trading-bot-architecture (execution layer)

## Environment Variables
```bash
DB_HOST=100.118.53.47
DB_PORT=5432
DB_NAME=ecosystem_central
DB_USER=memory_writer
DB_PASSWORD=Writer2026X
```

## Deployment Checklist
- [ ] Run references/schema.sql to create tables
- [ ] Insert sources from references/source_configs.json
- [ ] Insert entities from references/entity_keywords.json
- [ ] Deploy scripts/intel_scraper.py to /home/dealsdesk/scripts/
- [ ] Deploy scripts/intel_daily_eval.py to /home/dealsdesk/scripts/
- [ ] Create cron jobs via cronjob tool
- [ ] Grant DELETE/TRUNCATE on stats tables to memory_writer
- [ ] Add Discord bot tokens if using Discord sources