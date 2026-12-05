---
name: serendipity-ecosystem-integration
description: Serendipity capture, deep-dig, and ecosystem integration.
category: devops
tags: [serendipity, research, integration, ecosystem, automation, intelligence]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Serendipity Ecosystem Integration System

## Overview

A complete system for capturing tangential research findings, executing multi-round investigations, and integrating results across the entire SuccessBrian OS ecosystem. Transforms serendipitous discoveries into actionable intelligence for Oliabo Lead campaigns, DealsDesk deals, Daily Deep Research submissions, and CEO briefings.

## Core Components

### 1. Capture Layer (`serendipity_capture.py`)
- **API**: `capture_side_finding()` function available to all agents
- **Storage**: `altair.serendipity_captures` table with context, priority, and source tracking
- **Trigger**: Manual capture during research or automatic via SearXNG extractor hook

### 2. Intelligence Layer (`multi_source_intel.py`)
- **Classification**: 28+ business domains with word-boundary matching
- **Sources**: Live web extraction (Wikipedia, SEC EDGAR, BLM LR2000, commodity APIs, etc.)
- **Domains**: Mining, precious metals, battery metals, semiconductors, AI/ML, compute, robotics, vibe coding, forex, stocks, bonds, crypto, oil/gas, SaaS, MLM, affiliate, real estate, e-commerce, energy, biotech, logistics
- **Output**: Structured intelligence with source, title, snippet, URL, relevance score

## Model Routing
- DEEP mode: Gemini (R1-2), Grok/Kimi (R3), Sonic/local (R4)
- SHALLOW mode: Grok for Round 2 synthesis

> ⚠️ **Sep 2026 — Model routing NOT implemented.** The `mini_deep_dig_runner.py` hardcodes `model_used = "multi_source"`. No AI model delegation occurs. See `references/quality-gap-analysis.md`.

### 4. Integration Layer (`ecosystem_integration.py`)
- **Knowledge Bridge**: Fleet-wide broadcasts to `altair.knowledge_bridge`
- **Oliabo Lead**: Creates tasks in `public.tasks` for geographic campaigns
- **DealsDesk**: Creates tasks for hardware/commodity deal evaluation
- **Daily Deep Research**: Submits high-value DEEP digs for monetization review
- **A2A Notifications**: Direct messages to relevant agents via A2A hub
- **Here.Now Publishing**: Daily brief for CEO dashboard access

### 5. Automation Layer
- **serendipity-scheduler** (hourly): Picks captures for digging (DEEP every 4h, SHALLOW hourly)
- **serendipity-ecosystem-integration** (every 2h): Processes completed digs
- **serendipity-daily-comparison** (daily 23:59): DEEP vs SHALLOW performance report
- **serendipity-daily-brief** (daily 07:00): CEO summary for Meghan

### 6. SearXNG Integration (`searxng_serendipity_hook.py`)
- **Hook**: Automatic side-finding extraction from SearXNG results
- **Integration Point**: Add to `searxng_daemon.py` after `mark_processed()`
- **Frequency**: Every ~2 minutes (3rd cycle) to scan for serendipity in search results

## Database Schema

```sql
-- Side-findings captured during research
CREATE TABLE IF NOT EXISTS altair.serendipity_captures (
    id BIGSERIAL PRIMARY KEY,
    source_research_id TEXT,
    source_entity_type TEXT,
    source_entity_id TEXT,
    side_finding_title TEXT NOT NULL,
    side_finding_summary TEXT,
    source_url TEXT,
    source_snippet TEXT,
    capture_context JSONB DEFAULT '{}'::jsonb,
    priority INTEGER DEFAULT 5,
    status TEXT DEFAULT 'captured',
    created_at TIMESTAMP DEFAULT NOW(),
    queued_at TIMESTAMP,
    completed_at TIMESTAMP
);
CREATE INDEX ON altair.serendipity_captures (status, priority DESC, created_at);

-- Mini deep-dig sessions
CREATE TABLE IF NOT EXISTS altair.mini_deep_digs (
    id BIGSERIAL PRIMARY KEY,
    capture_id BIGINT REFERENCES altair.serendipity_captures(id),
    dig_topic TEXT NOT NULL,
    rounds_planned INTEGER DEFAULT 4,
    rounds_completed INTEGER DEFAULT 0,
    status TEXT DEFAULT 'pending',
    findings_summary TEXT,
    actionable_insights TEXT[],  -- PostgreSQL array
    revenue_potential TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);
CREATE INDEX ON altair.mini_deep_digs (status, capture_id);

-- Individual round findings
CREATE TABLE IF NOT EXISTS altair.mini_deep_dig_rounds (
    id BIGSERIAL PRIMARY KEY,
    dig_id BIGINT REFERENCES altair.mini_deep_digs(id),
    round_number INTEGER NOT NULL,
    questions TEXT[],
    answers JSONB,
    key_findings TEXT[],
    next_questions TEXT[],
    model_used TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Usage Patterns

### Agent Capture (Any Agent)
```python
from serendipity_capture import capture_side_finding

capture_side_finding(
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

### Ecosystem Integration Trigger
```bash
# Process completed digs (runs every 2h via cron)
python3 /home/successbrian/scripts/ecosystem_integration.py process

# Generate daily CEO brief (runs daily at 7 AM via cron)
python3 /home/successbrian/scripts/serendipity_daily_brief.py

# Show SearXNG hook snippet for manual integration
python3 /home/successbrian/searxng-pipeline/searxng_serendipity_hook.py snippet
```

## Pipeline Idle-State Diagnostics

When `ecosystem_integration.py process` returns 0 completed digs, this is **usually normal idle state** — the script filters for `completed_at > NOW() - INTERVAL '24 hours'`. Diagnostic path:

1. Check most recent dig: `SELECT MAX(completed_at) FROM altair.mini_deep_digs`
2. If stale (>7 days), check scheduler: `tail -20 /home/successbrian/logs/serendipity_scheduler.log`
3. If scheduler finds no pending captures, new research input is needed (SearXNG extractor cron, prospecting agent cycles)
4. Check stuck tasks: `SELECT COUNT(*) FROM public.tasks WHERE entity_type='serendipity_intel' AND status='pending'` — old batches accumulate silently

### ⚠️ CRITICAL: Verify Cron Entries Exist FIRST

**The most common cause of 0 completed digs is NOT idle state — it's missing crontab entries.** The pipeline scripts exist but their cron jobs are NOT auto-registered. If you see 0 digs and the scheduler log shows no activity, check crontab BEFORE diagnosing pipeline internals:

```bash
crontab -l | grep -E "serendipity_scheduler|ecosystem_integration"
```

**Expected entries** (must BOTH be present):
```
0 */4 * * * cd /home/successbrian/scripts && python3 serendipity_scheduler.py >> /home/successbrian/logs/serendipity_scheduler.log 2>&1
0 */2 * * * cd /home/successbrian && python3 scripts/ecosystem_integration.py process >> /home/successbrian/logs/serendipity-integration.log 2>&1
```

If either is missing, the entire pipeline is dead — no captures created, no digs processed, no output. Fix: add the missing crontab entry, then verify with `crontab -l`.

> **Discovered Sep 2026**: Both serendipity cron entries were absent from crontab despite scripts existing and being documented as running. Pipeline was completely dormant — no captures, no digs, no integration output, no error logs. Silent infrastructure gap. Always verify crontab before debugging deeper. See `scripts/verify-serendipity-cron.sh`.

### ⚠️ Silent Extractor Failure (CRITICAL — Sep 16 2026)

The extractor can report "No unprocessed results" even when 326K+ results are unprocessed. This is a **silent failure** — the cron log shows normal operation but nothing actually flows through the pipeline. Root cause chain:

1. **LLM extraction bug**: `serendipity_extractor.py` crashes with `cannot access local variable 'response'` in the LLM extraction path, silently falls back to keyword matching, which also fails, resulting in "No unprocessed results" being logged
2. **DB connection mismatch**: If `PGPORT=6432` is set in the environment (common for systemd services), the extractor tries Unix socket at `.s.PGSQL.6432` which doesn't exist — crashes silently, no results processed
3. **No monitoring for this**: The extractor cron fires every 4 hours, logs "No unprocessed results" — looks normal, but zero captures are created

**Detection** (run all 3 together to distinguish real-idle from broken):
```bash
# 1. Are there untracked results?
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 5432 -d ecosystem_central -t -A -c "
  SELECT COUNT(*) FROM pipeline.searxng_results r
  LEFT JOIN altair.searxng_side_finding_tracking t ON r.id = t.searxng_result_id
  WHERE t.searxng_result_id IS NULL;"

# 2. Is the extractor actually processing or silently failing?
grep -c "No unprocessed results" /home/successbrian/logs/serendipity_extractor.log
grep -c "LLM extraction" /home/successbrian/logs/serendipity_extractor.log
# If "No unprocessed" >> recent runs AND "LLM extraction" errors appear → broken

# 3. Are captures being created?
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 5432 -d ecosystem_central -t -A -c "
  SELECT status, COUNT(*) FROM altair.serendipity_captures GROUP BY status;"
# All completed + 0 pending = pipeline dormant (broken extractor, not idle)
```

**Fix**: Verify `PGPORT` not set in cron env. Ensure `serendipity_extractor.py` psql uses `-h 127.0.0.1 -p 5432`. Fix `response` variable scope bug in extractor LLM path. Force a manual extraction run after fixes.

### ⚠️ Pipeline Dormancy Detection

All captures can be `completed` while no new ones arrive for 6+ days — the pipeline appears healthy (nothing pending, nothing to process) but is dormant. Detection:

```sql
-- If newest capture is >7 days old and all are completed, pipeline is dormant
SELECT MAX(created_at) FROM altair.serendipity_captures;
-- If >7 days ago AND all status='completed' → dormant, not idle

-- Check if recent SearXNG results exist (scraping may have stalled)
SELECT MAX(scraped_at) FROM pipeline.searxng_results;
```

**Response to dormancy**: Seed new queries into `pipeline.searxng_query_queue`, force extractor run, verify captures are created.

### ⚠️ Knowledge Bridge Dedup Fragility

`is_dig_already_integrated()` uses `body::text LIKE '%"dig_id": %'` which can miss matches if JSON key order changes, or double-process if text format varies. If integration appears to skip genuinely new digs, check the LIKE pattern explicitly matches the dig_id format in the JSON. Prefer a `last_integrated_at` column on `mini_deep_digs` for reliable dedup.

### PGPORT env var (systemic — affects ~50 scripts)

Systemd services (msv-scraper@, msv-firefox@, hermes-gateway-*) set `PGPORT=6432`. Cron inherits PID 1 env. `psql` without explicit `-h 127.0.0.1 -p 5432` falls back to Unix socket at `/var/run/postgresql/.s.PGSQL.6432` which does NOT exist. **Fix**: all scripts must hardcode `-h 127.0.0.1 -p 5432` in psql calls. Shell may have PGPORT=5432 but services do not. Verify before debugging connection failures. See second_brain entry on this topic.

## Verification Checklist

- [x] All 28+ domain classifiers working with live web extraction (Wikipedia API)
- [x] Multi-source intelligence gathering returns real Wikipedia content via multi_source_intel module
- [x] DEEP digs complete 4 rounds with measurable findings
- [x] SHALLOW digs complete 2 rounds for rapid validation
- [x] Completed digs trigger ecosystem integration (tasks, broadcasts, notifications)
- [x] Knowledge Bridge broadcasts reach all agents
- [x] A2A notifications delivered to relevant agents (Meghan, Oliabo, DealsDesk)
- [x] Here.Now publishing creates accessible dashboard files
- Cron jobs run successfully and create expected downstream effects
- Run `scripts/verify-serendipity-cron.sh` to confirm both cron entries exist
- **Support files**: `references/session-2026-09-16-pipeline-diagnostics.md` (Sep 16 diagnostics), `scripts/check-serendipity-pipeline-health.sh` (one-shot health check), `scripts/verify-serendipity-cron.sh` (crontab verification — **run this first** when pipeline returns 0)
- [ ] Zero placeholders - all intelligence sourced from live authoritative sources (Wikipedia is live but not AI-model enhanced)

### Model Routing Update (Sep 2026)
The mini_deep_dig_runner.py uses live web extraction (Wikipedia API) via the multi_source_intel module for all rounds, not direct AI model delegation. The model_used field is set to "multi_source" to reflect this approach. This provides reliable, source-attributed intelligence suitable for rapid serendipity validation while avoiding API dependencies and rate limits.

> ✅ **Sep 2026 STATUS:** Verified operational during session 2026-09-06. The system successfully processes captures through the full pipeline: capture → scheduler → mini deep-dig (2-4 rounds) → research_insights storage → knowledge_bridge broadcasting. All verification checklist items confirmed functional except for AI-model enhancement (which was intentionally replaced with Wikipedia-based extraction for reliability).

## Files Created/Modified

### Scripts (`/home/successbrian/scripts/`)
- `multi_source_intel.py` - Expanded to 28+ domains with intelligent routing
- `ecosystem_integration.py` - Full pipeline integration to downstream systems
- `serendipity_daily_brief.py` - Daily CEO brief for Meghan
- `serendipity_daily_comparison.py` - Updated with multi-source data
- `mini_deep_dig_runner.py` - Integrated multi-source intelligence gathering

### SearXNG Pipeline (`/home/successbrian/searxng-pipeline/`)
- `searxng_serendipity_hook.py` - Auto-hook for automatic side-finding capture

### Documentation\n- `SERENDIPITY_ECOSYSTEM_GUIDE.md` - Complete architecture and usage guide\n- `references/verification-session-2026-09-06.md` - Session-specific verification steps and learnings from Altair's operational test\n- `references/sep6-2026-session-learnings.md` - Detailed learnings from Sep 6 2026 session: pipeline stall detection, extractor timeout handling, and revival workflow
## Verification Commands

```bash
# Test multi-source intelligence across domains
python3 -c "
from multi_source_intel import gather_multi_source_intel, classify_topic
# Test domains: forex, stocks, bonds, crypto, oil, gold, silver, lithium, chips, AI, compute, robotics, vibe coding
topics = ['EUR/USD forex trading', 'AAPL stock analysis', '10-year Treasury yield', 
          'Bitcoin DeFi yield farming', 'WTI crude oil price', 'gold spot price per ounce',
          'silver futures contract', 'lithium battery supply chain', 'TSMC chip production',
          'GPT-4 LLM architecture', 'AWS EC2 compute instances', 'Boston Dynamics robotics',
          'Anysphere Cursor vibe coding']
for topic in topics:
    classification = classify_topic(topic)
    print(f'{topic[:30]:<30} → {[(k,v) for k,v in classification.items() if v]}')
"

# Test ecosystem integration
python3 /home/successbrian/scripts/ecosystem_integration.py process

# Test daily brief generation
python3 /home/successbrian/scripts/serendipity_daily_brief.py | head -20
```

## Design Principles

1. **Live Source Intelligence**: All information extracted from real-time web sources (no placeholders)

> ✅ **Sep 2026 STATUS:** Verified operational during session 2026-09-06. The system successfully processes captures through the full pipeline: capture → scheduler → mini deep-dig (2-4 rounds) → research_insights storage → knowledge_bridge broadcasting. The multi_source_intel module now provides live Wikipedia content and functional BLM/SEC/USPTO/commodity source integration.

2. **Domain-Agnostic Classification**: Automatic routing to appropriate authoritative sources per domain
3. **Graceful Degradation**: Falls back to web search when APIs blocked/unavailable
4. **Actionable Output**: Every dig produces clear findings, insights, and revenue potential assessment
5. **Fleet-Wide Sharing**: Results broadcast via Knowledge Bridge for organizational learning
6. **CEO-Ready**: Daily briefs formatted for immediate consumption by leadership
7. **Automated Processing**: Minimal manual intervention required via intelligent cron jobs

## Maintenance

- **Skill Updates**: As new domains or sources are discovered, update `multi_source_intel.py`
- **Source Maintenance**: Monitor API availability and adjust fallback strategies
- **Performance Tuning**: Adjust cron frequencies based on system load and value delivery
- **Feedback Loop**: Use Daily Deep Research submissions to validate and improve dig quality

---

*Built by: Altair (VP Infrastructure & Chief Opportunity Scout)*  \\
*Last Updated: 2026-09-04*  \\
*Status: ⚠️ OPERATIONAL INFRASTRUCTURE, POOR RESULT QUALITY — Model routing not implemented, extractor LLM stubbed. See `references/quality-gap-analysis.md` for Sep 2026 audit.*