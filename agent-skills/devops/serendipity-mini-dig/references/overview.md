# Serendipity Capture + Mini Deep-Dig

## Overview
This skill implements a "serendipity capture + mini deep-dig" pattern for research workflows with **two concurrent modes**:

1. **DEEP** (every 4 hours at :00): Priority ≥6, limit 3, full 4-round dig
2. **SHALLOW** (every hour at :00): Priority ≥4, limit 2, 2-round dig (verify + combined angle/verdict)

Both modes run daily and are compared at 11:59 PM to track which brings better intel.

## Files
- `serendipity_capture.py` - API for capturing side-findings from any research context
- `serendipity_scheduler.py` - Cron job runner (every hour) that processes pending captures in DEEP or SHALLOW mode
- `mini_deep_dig_runner.py` - Executes individual dig rounds with multi-source web extraction (handles both modes)
- `serendipity_extractor.py` - Integrates with SearXNG pipeline to auto-extract side-findings from search results
- `serendipity_daily_comparison.py` - Daily comparison of DEEP vs SHALLOW performance
- `multi_source_intel.py` - Multi-source intelligence gatherer (Wikipedia, BLM LR2000, SEC EDGAR, USPTO, Commodity)

## Database Tables
- `altair.serendipity_captures` - Stores captured side-findings
- `altair.mini_deep_digs` - Tracks mini deep-dig sessions (includes `dig_mode` column)
- `altair.mini_deep_dig_rounds` - Stores individual round questions/answers

## Cron Jobs
| Job | Schedule | Description |
|-----|----------|-------------|
| `serendipity-scheduler` | `0 * * * *` (hourly) | Runs DEEP at hours 0,4,8,12,16,20; SHALLOW otherwise |
| `serendipity-daily-comparison` | `59 23 * * *` (11:59 PM) | Compares DEEP vs SHALLOW performance |

## Dig Protocols

### DEEP Mode (4 Rounds)
| Round | Focus | Source Strategy |
|-------|-------|----------------|
| 1 | Landscape & Verification | Wikipedia + BLM/SEC/USPTO (topic-based) |
| 2 | Economics & Mechanics | SEC filings for financials, commodity context, BLM for claim details |
| 3 | Our Angle (revenue path) | All sources combined for business model analysis |
| 4 | Decision & Handoff | Synthesis of all findings |

### SHALLOW Mode (2 Rounds)
| Round | Focus | Source Strategy |
|-------|-------|----------------|
| 1 | Landscape & Verification | Wikipedia + targeted BLM/SEC |
| 2 | Combined: Economics + Angle + Verdict | All sources + revenue assessment |

## Multi-Source Intelligence Sources

| Source | What It Provides | When Used |
|--------|------------------|-----------|
| **Wikipedia** | General context, technical background, project descriptions, commodity info | Always (baseline) |
| **BLM LR2000 / MLRS** | Mining claim status, ownership, serial numbers, geographic data | Mining claims, placer claims, mineral exploration |
| **SEC EDGAR** | Public company filings (10-K, 10-Q, 8-K), financials, insider transactions | Company research, startup funding, public miners |
| **USPTO** | Patent status, inventors, assignees, claims | IP research, technology validation |
| **Commodity (via Wikipedia)** | Price context, market data, production stats | Gold, silver, lithium, copper valuation |

## Integration Points
- **SearXNG Pipeline**: `searxng_daemon.py` calls extractor after storing results
- **Agents**: Any agent can call `capture_side_finding()` during research
- **Knowledge Bridge**: Completed digs broadcast to `altair.knowledge_bridge`
- **Daily Deep Research**: High-priority digs can be submitted as research ideas

## Example Usage
```python
# During research on John Smith at Acme Company
from serendipity_capture import capture_side_finding

capture_side_finding(
    source_research_id="oliabo-edina:prospect_12345",
    source_entity_type="person",
    source_entity_id="person_unified.people.id:98765",
    side_finding_title="Abandoned gold mine near Yuma, AZ - mineral rights available",
    side_finding_summary="Search for John Smith at Acme returned BLM filing for mineral claim near Yuma. Could be land acquisition play.",
    source_url="https://blm.gov/mineral-claims/...",
    source_snippet="Bureau of Land Management recording shows active claim #AZ-2024-045671 for precious metals near Yuma...",
    capture_context={"original_query": "\"John Smith\" \"Acme Company\"", "agent": "oliabo-edina"},
    priority=7
)
```

## Comparison Logic
The daily comparison evaluates:
1. **High-value rate**: `high_value_digs / completed_digs` (revenue_potential in medium/high)
2. **Throughput**: Total completed digs
3. **Speed**: Average minutes per dig

Winner determination: higher high-value rate wins; tie-breaks on throughput.

## Verification
- Tables created in altair schema with `dig_mode` column
- Capture API works from any agent context
- Scheduler picks up captures in correct mode based on hour
- Round executor handles both 2-round and 4-round protocols
- Model selection adapts to mode (SHALLOW uses Grok for Round 2)
- Findings stored with cross-links to original research
- Revenue potential assessed against $150+/txn floor
- Knowledge bridge broadcast for medium+ digs
- Daily comparison runs and broadcasts winner to fleet
- Multi-source intel gathers from Wikipedia, BLM, SEC, USPTO, commodity sources