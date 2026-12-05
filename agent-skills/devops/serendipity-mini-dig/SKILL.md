---
name: serendipity-mini-dig
description: Capture research side-findings; spin up mini deep-digs.
category: devops
tags: [research, serendipity, deep-dig, searxng, knowledge-capture]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Serendipity Capture + Mini Deep-Dig

## The Pattern

During any research (person lookup, company intel, market scan), SearXNG/web results often surface **tangentially interesting things** — a gold mine near Yuma while researching John Smith at Acme Company, a forgotten patent while digging into a competitor's tech stack, a regulatory filing while hunting for contact info.

**Don't lose these.** Capture → Queue → Mini Deep-Dig → Store → Cross-link.

## Architecture

```
┌──────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│  Primary Research │────▶│  Side-Finding   │────▶│  Capture Queue   │
│  (John Smith)     │     │  Extractor      │     │  (DB table)      │
└──────────────────┘     └─────────────────┘     └────────┬─────────┘
                                                          │
                                                          ▼
                        ┌─────────────────┐     ┌──────────────────┐
                        │  Mini Deep-Dig  │◀───│  Scheduler /     │
                        │  (3-5 rounds)   │     │  On-Demand       │
                        └────────┬────────┘     └──────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐     ┌──────────────────┐
                        │  Store Findings │────▶│  Cross-Link to   │
                        │  (research_     │     │  Original Entity │
                        │   _insights)    │     │  (John Smith)    │
                        └─────────────────┘     └──────────────────┘
```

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
    capture_context JSONB DEFAULT '{}',
    priority INTEGER DEFAULT 5,
    status TEXT DEFAULT 'captured',
    created_at TIMESTAMP DEFAULT NOW(),
    queued_at TIMESTAMP,
    completed_at TIMESTAMP
);
CREATE INDEX ON altair.serendipity_captures (status, priority DESC, created_at);

-- Mini deep-dig sessions (3-5 rounds each)
CREATE TABLE IF NOT EXISTS altair.mini_deep_digs (
    id BIGSERIAL PRIMARY KEY,
    capture_id BIGINT REFERENCES altair.serendipity_captures(id),
    dig_topic TEXT NOT NULL,
    rounds_planned INTEGER DEFAULT 4,
    rounds_completed INTEGER DEFAULT 0,
    status TEXT DEFAULT 'pending',
    findings_summary TEXT,
    actionable_insights TEXT[],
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

## Capture API (Python)

```python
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

## Mini Deep-Dig Execution

### Trigger Modes
1. **Scheduled**: Cron picks top 3 `priority >= 6` captures every 4 hours
2. **On-Demand**: Altair calls `start_mini_dig(capture_id)`
3. **Batch Nightly**: 2am librarian shift processes backlog

### Dig Protocol (4 Rounds Standard)

**Round 1 — Landscape & Verification**
- Is this real? (primary sources, gov filings, news)
- Who are the players? (companies, claimants, regulators)
- Current status? (active, dormant, contested)

**Round 2 — Economics & Mechanics**
- What's the value? (commodity prices, land values, deal comps)
- How does the deal work? (claim staking, royalties, purchase, lease)
- Barriers to entry? (capital, permitting, expertise, access)

**Round 3 — Our Angle**
- Can we participate? (direct, affiliate, info product, lead gen)
- $150+/transaction filter — does it clear Brian's floor?
- What's the first $1k step?

**Round 4 — Decision & Handoff**
- Verdict: pursue / monitor / archive
- If pursue: create dev_task, knowledge_bridge to relevant VP
- Cross-link back to original entity

### Model Selection
- Round 1-2: Gemini (broad knowledge, gov docs, technical)
- Round 3: Grok or Kimi (unconventional angles, first-principles)
- Round 4: Sonic or local (synthesis, decision framework)

## Integration Points

- **SearXNG Pipeline**: `searxng_daemon.py` runs side-finding extractor on snippets
- **Forensic Search**: Technical findings (patents, CVEs) → forensic-search agent
- **Daily Deep Research**: High-priority digs → submit as Idea, monetization-manager verifies
- **Knowledge Bridge**: Completed digs with `revenue_potential >= 'medium'` → broadcast to all, tag relevant VPs

## Example Flow

1. Oliabo-Edina researches "John Smith Acme Company Minneapolis"
2. SearXNG returns BLM mineral claim near Yuma, AZ
3. Extractor catches it → `capture_side_finding()` priority=7
4. 4-hour scheduler picks it up → creates mini_deep_digs, launches Round 1
5. Round 1 (Gemini): Claim active, gold/silver, owned by "Desert Ridge Mining LLC" (shell)
6. Round 2 (Grok): Shell traces to Canadian junior miner. Land value $2.3M.
7. Round 3 (Kimi): Option contract. $10k earnest → 90-day DD. Affiliate = $5k/close.
8. Round 4: Verdict = PURSUE (medium). dev_task for Oliabo land acquisition. knowledge_bridge to Meghan.
9. Cross-link: original John Smith research now has "gold mine near Yuma" as linked insight

## Files

- `/home/successbrian/scripts/serendipity_capture.py` — Capture API
- `/home/successbrian/scripts/serendipity_scheduler.py` — 4-hour cron scheduler
- `/home/successbrian/scripts/mini_deep_dig_runner.py` — Round executor (delegation-based)
- `/home/successbrian/scripts/serendipity_extractor.py` — LLM side-finding detector for SearXNG results

## Verification Checklist

- [ ] Tables created in altair schema
- [ ] Capture API works from any agent context
- [ ] Scheduler picks up captures and launches digs
- [ ] Round executor delegates to models via A2A/kilocode
- [ ] Findings stored in research_insights + cross-linked
- [ ] Revenue potential assessed against $150+/txn floor
- [ ] Knowledge bridge broadcast for medium+ digs