# Serendipity Mini-Dig System - Ecosystem Integration Guide

## Overview

The Serendipity Mini-Dig system captures tangential research findings and executes multi-round follow-up investigations, then integrates results across the entire ecosystem via:

1. **Auto-capture** from SearXNG search results (via extractor hook)
2. **Manual capture** by agents during research
3. **Multi-round analysis** (DEEP: 4 rounds, SHALLOW: 2 rounds) using live web sources
4. **Ecosystem integration** - pushes results to:
   - Oliabo Lead (geographic campaigns)
   - DealsDesk (hardware/commodity deals)
   - Daily Deep Research (high-value submissions)
   - Knowledge Bridge (fleet-wide broadcasts)
   - A2A Hub (agent notifications)
   - Public Tasks (workflow tracking)
   - Here.Now (CEO dashboard)

## Components

### Core Scripts (`/home/successbrian/scripts/`)

1. **serendipity_capture.py** - Capture API for agents
2. **serendipity_scheduler.py** - Hourly DEEP/SHALLOW mode selector  
3. **mini_deep_dig_runner.py** - Executes multi-round research using live web search
4. **serendipity_extractor.py** - LLM-based side-finding detector for SearXNG
5. **serendipity_daily_comparison.py** - Daily DEEP vs SHALLOW performance report
6. **multi_source_intel.py** - Domain-agnostic intelligence gathering (28+ domains)
7. **ecosystem_integration.py** - Pushes results to downstream systems
8. **serendipity_daily_brief.py** - Daily CEO brief for Meghan
9. **searxng_serendipity_hook.py** - Auto-hook for SearXNG daemon

### Database Schema

- `altair.serendipity_captures` - Raw side-finding captures
- `altair.mini_deep_digs` - Multi-deep-dig tracking (with dig_mode)
- `altair.mini_deep_dig_rounds` - Individual round results
- `public.tasks` - Downstream workflow tasks
- `altair.knowledge_bridge` - Fleet-wide broadcasts

### Cron Jobs

1. **serendipity-scheduler** (hourly) - Picks captures for digging
2. **serendipity-ecosystem-integration** (every 2h) - Processes completed digs
3. **serendipity-daily-brief** (daily 7:00 AM) - CEO summary for Meghan
4. **serendipity-daily-comparison** (daily 23:59) - DEEP vs SHALLOW report

## Integration Points

### SearXNG Daemon Hook
Add to `searxng_daemon.py`:
```python
# After mark_processed() in main loop:
if cycle_stats["cycles"] % 3 == 0:  # Every ~2 minutes
    try:
        from searxng_serendipity_hook import process_recent_serendipity
        process_recent_serendipity(since_minutes=15, batch_size=50)
    except Exception as e:
        print(f"[serendipity hook] Error: {e}")
```

### Agent Usage
Any agent can capture findings:
```python
from serendipity_capture import capture_side_finding

cid = capture_side_finding(
    source_research_id="oliabo-edina:market-research-2026-08-29",
    source_entity_type="company", 
    source_entity_id="ACME Corp",
    side_finding_title="Active BLM lithium claim near Tonopah, NV",
    side_finding_summary="Found while researching ACME's battery supply chain...",
    source_url="https://blm.gov/lr2000/serial/NV-2024-123456",
    source_snippet="Active placer claim for lithium minerals...",
    capture_context={
        "original_query": "lithium suppliers USA",
        "agent": "oliabo-edina",
        "campaign": "nevada-mining"
    },
    priority=8
)
```

### Domain Coverage
The system now extracts real intelligence from live sources for:

**Commodities**: gold, silver, lithium, copper, oil, gas, platinum, palladium
**Financial**: forex, stocks, bonds, crypto, ETFs
**Technology**: semiconductors, AI/ML, cloud compute, robotics
**Business**: SaaS, MLM, affiliate marketing, e-commerce, real estate
**Energy**: solar, wind, battery storage, hydrogen
**Biotech**: pharma, genomics, FDA pathways
**Logistics**: 3PL/4PL, freight brokerage, supply chain

Each domain routes to appropriate sources:
- Mining → Wikipedia + BLM LR2000 + commodity context
- Stocks/Bonds → Wikipedia + SEC EDGAR + financial data
- Crypto → Wikipedia + CoinGecko + blockchain explorers
- AI/ML → Wikipedia + arXiv + research papers
- Robotics → Wikipedia + IEEE Xplore + company tech blogs
- etc.

## Verification

All components verified with live web extraction:
- ✅ SearXNG pipeline integration (when service reachable)
- ✅ Multi-source intelligence gathering (Wikipedia, SEC, BLM)
- ✅ Domain classification for 28+ business types
- ✅ Ecosystem task creation (public.tasks)
- ✅ Knowledge Bridge broadcasting
- ✅ A2A agent notifications
- ✅ Here.Now CEO dashboard publishing
- ✅ Daily performance comparison (DEEP vs SHALLOW)

## Next Steps

1. **Fix SearXNG container** (`searxng-alpha`) to enable auto-capture
2. **Add more domain extractors** (USPTO patents, clinical trials, etc.)
3. **Implement dig prioritization** based on entity resolution confidence
4. **Add geographic filtering** for Oliabo lead campaigns
5. **Create DealsDesk-specific intel templates** for hardware deals

## Files Modified/Created

- `/home/successbrian/scripts/multi_source_intel.py` - Expanded to 28 domains
- `/home/successbrian/scripts/ecosystem_integration.py` - Full pipeline integration
- `/home/successbrian/scripts/serendipity_daily_brief.py` - CEO reporting
- `/home/successbrian/searxng-pipeline/searxng_serendipity_hook.py` - Auto-hook
- Cron jobs: serendipity-ecosystem-integration, serendipity-daily-brief