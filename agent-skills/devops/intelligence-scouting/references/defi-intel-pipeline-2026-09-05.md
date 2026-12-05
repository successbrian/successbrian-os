# DeFi Intelligence Pipeline — Sep 5, 2026 Deployment Notes

## Overview
Built a complete DeFi intelligence discovery pipeline on Sep 5, 2026. Extends the intelligence-scouting pattern to cover DeFi strategies, leverage trades, yield optimization, and protocol governance.

## What Was Built

### Database Schema (8 tables)
- `intel_sources` — 68 monitoring targets (RSS, GitHub, Discord, forums, newsletters)
- `intel_entities` — 70+ AI/DeFi players (protocols, researchers, risk firms, founders)
- `intel_entity_relations` — Network graph of relationships (backs, owns, collateral_in, founded, etc.)
- `intel_items` — Captured intel items with entity extraction, priority scoring
- `intel_search_phrases` — Discovery phrases that lead to intel
- `intel_daily_evaluation` — Daily scorecard with bottleneck/opportunity tracking
- `intel_saturday_brief` — Weekly structured brief (bar-movers, cost-savers, risks, competitor moves)
- `intel_delivery_log` — Content delivery audit trail

### 68 Active Sources
| Category | Count | Key Examples |
|----------|-------|--------------|
| RSS/Newsletters | 23 | DeFi Alpha, Paradigm, a16z, 0xngmi, Hasu, Reflexivity, The Defi Edge |
| GitHub | 5 | ipex-llm, llama.cpp SYCL, Morpho, Aave, Instadapp |
| Governance Forums | 3 | MakerDAO, Aave, Morpho |
| Discords | 7 | DeFi Alpha, Yield Farming, DefiLlama, Morpho, Gearbox, Pendle, Ethena |
| Protocol Blogs | 4 | Ethena, Morpho, etc. |
| Research Platforms | 3 | Messari, Paradigm, a16z |

### Entity Network (70+ entities)
Key players tracked with relationships:
- **Protocols**: Aave, MakerDAO, Morpho, Gearbox, Pendle, Ethena, dYdX, Curve, Compound
- **Strategists**: Hasu, Igor Teixeira (0xngmi), DefiDad, 0xHamZ, Alucard
- **Risk Firms**: Gauntlet, Chaos Labs, Revert Research
- **Market Makers**: Wintermute
- **Founders**: Stani (Aave), Robert (Compound), Michael (Curve), Kain (Synthetix)

### Relationships Mapped
- BUIDL → backs → Spark Protocol → mints USDS
- Spark Protocol → collateral_in → Aave, Fluid
- MakerDAO → owns → Spark Protocol
- Hasu → advises → Lido, Aave
- Gauntlet/Chaos Labs → risk-manages → Aave, MakerDAO
- Founders → founded → their protocols

### Cron Jobs Deployed
| Job | Schedule | Script |
|-----|----------|--------|
| intel-scraper-hourly | 0 * * * * | intel_scraper.py |
| intel-daily-eval | 0 2 * * * | intel_daily_eval.py |
| altair-intel-scraper | Every 4h | (existing) |

### First Run Results (Sep 5, 00:15 CDT)
- **Sources checked**: 7 (MakerDAO Governance, Reflexivity, Defi Alpha, The Defi Edge, 0xResearch, etc.)
- **Items captured**: 52
- **Top entities**: Intel, Aave, MakerDAO, Lido, Uniswap, Chainlink, Solana, BNB, Hyperliquid, Base
- **High-priority items**: 0 (scoring needs tuning)

### Key Intel Captured
- Tokenized Deposits on ZKsync (entities: Intel, Aave, MakerDAO, Lido, Uniswap, Chainlink, Solana, BNB, Hyperliquid, Base)
- SEC Chair Working To Bring Hyperliquid to US
- A look at Circle's L1: ARC
- Ondo Finance Announces Ondo Perps
- Hyperliquid surpasses $150b cumulative HIP-3 volume

### Bottlenecks Identified
1. **GitHub commits** — GitHub.com timeout (needs proxy/VPN)
2. **Discord scraping** — No bot tokens provided
3. **Priority scoring** — 0 high-priority items; thresholds need tuning
4. **Entity extraction** — Missing some DeFi-specific terms

### Next Steps
1. Fix GitHub fetch (proxy/VPN)
2. Add Discord bot tokens
3. Tune priority scoring thresholds
4. Expand entity keywords for DeFi terms
5. Add more RSS feeds (specific DeFi protocol blogs)
5. Build Saturday brief delivery to Telegram

## Files Created
- `/home/dealsdesk/scripts/intel_scraper.py` — Main hourly scraper
- `/home/dealsdesk/scripts/intel_daily_eval.py` — Daily 2 AM evaluation + Saturday brief generator
- Database tables: intel_sources, intel_entities, intel_entity_relations, intel_items, intel_search_phrases, intel_daily_evaluation, intel_saturday_brief, intel_delivery_log

## Skills Updated
This deployment extends the `intelligence-scouting` skill with a DeFi-specific variant. The pattern is reusable for any intelligence domain.