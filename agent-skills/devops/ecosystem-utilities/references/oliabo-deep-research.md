# Oliabo Deep Research Patterns

## Overview

The Oliabo deep research module provides four research pillars that feed the content factory and video extraction pipeline with strategic intel.

## Four Research Pillars

### 1. Competitor Video Analysis
Extracts messaging themes, claims, gaps, sentiment, and engagement scores from competitor videos.

**Input:** YouTube video URL
**Output:** `CompetitorVideo` dataclass with analysis results
**Storage:** `research_competitor_videos` table

**Key functions:**
- `analyze_competitor_video(url)` — full analysis pipeline
- `_extract_messaging_themes(transcript, title, description)` — theme extraction via regex patterns
- `_extract_claims(transcript, description)` — claim extraction
- `_identify_gaps(transcript, themes, claims)` — gap identification (what competitor doesn't say)
- `_analyze_sentiment(transcript)` — positive/neutral/negative classification
- `_calculate_engagement_score(intel)` — views-per-minute normalized score

### 2. Content Opportunity Discovery
Scans 15 health/wellness topic clusters, scores by search volume × (1 - competition) × trend boost.

**Output:** `ContentOpportunity` dataclass
**Storage:** `research_content_opportunities` table

**Topic clusters:**
- Weight management, gut health, sleep, cognitive, joint health, immune, energy, stress, heart health, skin health, home fitness, recovery, nutrition, mental health, mood

### 3. Market Signal Extraction
Detects emerging trends from competitor video themes and sentiment shifts.

**Output:** `MarketSignal` dataclass
**Storage:** `research_market_signals` table

### 4. Keyword Gap Research
Finds keywords competitors rank for that we don't.

**Output:** `KeywordGap` dataclass
**Storage:** `research_keyword_gaps` table

## Integration Pattern

```
Deep Research → A2A Broker → Content Factory → Knowledge Bridge
     ↓
  research_integration.py routes findings to:
  - Content factory (JSON batch files)
  - A2A broker (market signals)
  - Knowledge bridge (cross-agent learning)
```

## Pitfalls

### JSONB unnest
`unnest()` does NOT work on JSONB columns. Use `jsonb_array_elements_text()` instead:
```sql
-- WRONG:
SELECT unnest(messaging_themes) FROM research_competitor_videos;
-- CORRECT:
SELECT jsonb_array_elements_text(messaging_themes) FROM research_competitor_videos;
```

### research_batches directory
The research integration writes batch JSON files to `/home/dealsdesk/scrapers/research_batches/`. This directory must exist before the integration runs. The `route_opportunities_to_content_factory()` function creates it automatically, but manual runs should ensure it exists first.

### Scheduling
Deep research runs every 6 hours via cron job `oliabo-deep-research`. The cron script is at `/home/dealsdesk/scripts/oliabo_deep_research_cron.sh`.

## CLI Reference

```bash
# Full research cycle
python3 oliabo_deep_research.py full

# Competitor video analysis
python3 oliabo_deep_research.py competitor --urls "https://youtube.com/..."

# Content opportunity discovery
python3 oliabo_deep_research.py opportunities --limit 10

# Market signal extraction
python3 oliabo_deep_research.py signals

# Keyword gap research
python3 oliabo_deep_research.py keyword-gaps --limit 10

# List stored data
python3 oliabo_deep_research.py list --type videos --limit 10
python3 oliabo_deep_research.py list --type opportunities --limit 10
python3 oliabo_deep_research.py list --type signals --limit 10
python3 oliabo_deep_research.py list --type gaps --limit 10

# Run as daemon
python3 oliabo_deep_research.py daemon --interval 6
```

## Database Tables

| Table | Purpose |
|-------|---------|
| `research_competitor_videos` | Competitor video analysis results |
| `research_content_opportunities` | Trending content opportunities |
| `research_market_signals` | Emerging market signals |
| `research_keyword_gaps` | Keyword gap opportunities |
| `research_sessions` | Research cycle tracking |
| `research_integration_log` | Integration action log |

## See Also

- `ecosystem-utilities` skill — full reference for all ecosystem utilities
- `a2a-protocol` skill — A2A broker pattern for routing research findings