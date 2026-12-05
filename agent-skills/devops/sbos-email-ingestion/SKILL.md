---
name: sbos-email-ingestion
description: "SBOS email ingestion upgrade — when the system checks email, it ingests those emails into the ecosystem and fully scours all intel to add value. Massive upgrade to SBOS making email a first-class data source."
tags: [email, ingestion, intel-scouring, sbos, ecosystem, pipeline]
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [email, ingestion, intel-scouring, sbos, ecosystem, pipeline]
    related_skills: [himalaya, incoming-intel-processing, agent-architecture]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Email Ingestion Upgrade

When the system checks email, it no longer just reads and forgets. It ingests, scours for intelligence, classifies, and routes to every subsystem in the ecosystem. No piece of actionable intel is ever wasted.

## Trigger

- Email checking is part of heartbeat polls (already exists via Himalaya)
- New emails arrive and need to be processed for ecosystem value
- Brian wants the system to "fully scour all intel presented by that email to add value to the ecosystem"

## Architecture

```
Email arrives (any source)
  ↓
[Email Monitor] — systemd service, runs Himalaya checks on schedule
  ↓
[Ingestion Pipeline] — extracts raw content, attachments, metadata
  ↓
[Intel Scour Engine] — LLM analysis extracts actionable intelligence
  ↓
[Value Router] — classifies intel and routes to subsystems
  ↓
├── → DealsDesk (pricing data, vendor intel, deal opportunities)
├── → Oliabo (prospect data, lead intel, contact info)
├── → Content VP (content angles, trending topics, audience signals)
├── → Revenue VP (revenue opportunities, affiliate intel, payout data)
├── → Altair (infrastructure intel, hardware deals, system alerts)
├── → Meghan (revenue claims verification, business decisions)
└── → Review Queue (unclassified intel, needs human decision)
```

## Components

### 1. Email Monitor Service
- Systemd service: `sbos-email-monitor.service`
- Runs Himalaya checks every 15 min during business hours, hourly overnight
- Compares against last-check timestamp (stored in `email_monitor_state.json`)
- Triggers ingestion pipeline for each new message
- Reports new mail count to SBOS telemetry

### 2. Ingestion Pipeline
- Reads email via `himalaya message read <id> --output json`
- Extracts: from, to, subject, date, body (plain text + HTML), attachments
- Saves attachments to `~/.hermes/profiles/altair/inbox/attachments/<email_id>/`
- Normalizes body text (strip signatures, quoted replies, HTML tags)
- Creates normalized document in `email_intel` database table

### 3. Intel Scour Engine
- LLM analysis (Gemini) extracts 9 dimensions of intelligence:
  - pricing_intel, vendor_intel, opportunity_intel, lead_intel
  - content_intel, revenue_intel, infra_intel, decision_intel, alert_intel
- Uses Gemini pricing fallback prompt pattern when eBay/API data unavailable
- Stores extracted intelligence JSON in `email_intel.intelligence` column

### 4. Value Router
- Classifies each email's intel and routes to appropriate subsystems
- Routing rules map classifications to subsystems (see architecture diagram)
- Ambiguous intel goes to review queue for human decision

### 5. Review Queue
- Unclassified or ambiguous intel gets human decision
- Database table: `public.email_review_queue`
- Tracks confidence, suggested route, actual route, reviewer

## Database Tables

### `public.email_intel`
```sql
CREATE TABLE public.email_intel (
    id SERIAL PRIMARY KEY,
    email_id TEXT NOT NULL,
    from_addr TEXT,
    to_addrs TEXT[],
    subject TEXT,
    received_at TIMESTAMPTZ,
    body_text TEXT,
    body_html TEXT,
    attachments JSONB DEFAULT '[]',
    raw_source TEXT,
    intelligence JSONB DEFAULT '{}',
    classification TEXT,
    routed_to TEXT[],
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### `public.email_review_queue`
```sql
CREATE TABLE public.email_review_queue (
    id SERIAL PRIMARY KEY,
    email_intel_id INTEGER REFERENCES email_intel(id),
    intel_summary TEXT,
    classification_confidence FLOAT DEFAULT 0.0,
    suggested_route TEXT,
    actual_route TEXT,
    reviewer TEXT,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### `public.email_telemetry`
```sql
CREATE TABLE public.email_telemetry (
    id SERIAL PRIMARY KEY,
    email_id TEXT,
    event_type TEXT,
    event_data JSONB,
    processing_time_ms INTEGER,
    intel_value TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Intel Scour Prompt Template

When scouring an email, use this Gemini prompt:

```
Analyze this email for actionable intelligence. Extract everything of value.

Email:
From: {from}
Subject: {subject}
Body: {body}

Extract and return as JSON with these fields:
- pricing_intel: any prices, deals, costs, or financial data
- vendor_intel: companies, products, services, vendor names
- opportunity_intel: business opportunities, launches, events, promotions
- lead_intel: people, contacts, prospects, organizations
- content_intel: topics, angles, trends, audience signals
- revenue_intel: revenue opportunities, payouts, commissions, sales
- infra_intel: hardware, systems, network, infrastructure changes
- decision_intel: things requiring a decision or action
- alert_intel: urgent items, deadlines, problems, warnings
- overall_value: high/medium/low — how valuable is this email to the ecosystem?
- recommended_action: what should be done with this email?

Format: valid JSON only. No commentary.
```

## Daily Workflow

```
7:00am  — Email Monitor checks inbox (first check of day)
         → New emails ingested into email_intel table
         → Intel Scour Engine analyzes each
         → Value Router classifies and routes
         → DealsDesk gets pricing/vendor intel
         → Oliabo gets lead/prospect intel
         → Content VP gets content angles
         → Revenue VP gets revenue opportunities
         → Altair gets infrastructure intel
         → Meghan gets decisions/alerts
         → Review Queue gets ambiguous items

7:30am  — Daily briefing includes email intel summary

Throughout day — Email Monitor checks every 15 minutes
         → New emails processed immediately
         → Alerts broadcast to Telegram if urgent

5:30pm  — Shift-end: email intel summary for Meghan
         → Review queue items flagged for human decision
         → Unprocessed emails carried to next day

Overnight — Email Monitor checks hourly
         → Lower priority intel processed
         → No alerts unless critical
```

## Integration Points

| Subsystem | Integration | Data Flow |
|-----------|-------------|-----------|
| DealsDesk | `email_intel` → `inventory_items`, `sourcing_pipeline` | Pricing intel auto-enters DealsDesk |
| Oliabo | `email_intel` → `prospects`, `campaigns` | Lead intel auto-enters Oliabo pipeline |
| Content VP | `email_intel` → content ideas table | Content angles auto-enter ideas |
| Revenue VP | `email_intel` → revenue pipeline tracking | Revenue intel auto-enters revenue VP |
| Altair | `email_intel` → inventory, infrastructure alerts | Infra intel auto-enters Altair's domain |
| Meghan | `email_intel` → review queue for decisions | Decision intel sent to Telegram |

## Deployment Order

| Phase | Component | Effort |
|-------|-----------|--------|
| 1 | Email Monitor service + state tracking | 1 day |
| 2 | Ingestion pipeline + `email_intel` table | 1 day |
| 3 | Intel Scour Engine + Gemini prompt | 2 days |
| 4 | Value Router + routing rules | 1 day |
| 5 | Review Queue + human decision workflow | 0.5 day |
| 6 | Integration with DealsDesk, Oliabo, VPs | 1 day |
| 7 | Telemetry + reporting | 0.5 day |
| 8 | Testing, tuning, hardening | 1 day |
| **Total** | | **~8 days** |

## Pitfalls

### ⚠️ PITFALL — Email Credentials in Database
Email credentials must NOT be stored in the database. Store them in `~/.hermes/profiles/altair/.credentials.env` (not tracked by git). The ingestion pipeline reads credentials from the env file, not from the DB.

### ⚠️ PITFALL — PII in Email Body
Email body text is stored in the DB for intel extraction. PII (names, phone numbers, addresses) must be redacted from the intelligence JSON but can remain in the raw body_text for audit purposes. Use a PII redaction step in the ingestion pipeline before storing intelligence.

### ⚠️ PITFALL — Attachment Handling
Email attachments can be malicious. Save attachments to a restricted directory (`~/.hermes/profiles/altair/inbox/attachments/<email_id>/`) with 600 permissions. Never auto-execute or auto-open attachments. Only save them for manual review if needed.

### ⚠️ PITFALL — Gmail SMTP vs IMAP Power Cables
M40 GPUs use 8-pin EPS (CPU) power connectors, NOT standard 8-pin PCIe graphics cables. Forcing a PCIe cable into an M40 can fry the card or the PSU. This applies to any hardware procurement — verify power connector types before purchasing cables or adapters.

### ⚠️ PITFALL — Form Factor Traps (2230 vs 2280 NVMe)
The cheapest NVMe drives on eBay are often 2230 form factor (tiny, for laptops/Steam Deck). They need a physical extension bracket to mount in a standard desktop 2280 motherboard slot. Always verify form factor before purchasing.

### ⚠️ PITFALL — 12GB vs 24GB M40 Trap
M40 12GB models sell for $33-60 while 24GB models sell for $145+. The 12GB models are useless for our fleet (need 24GB minimum). Always verify memory size in the listing title and description before purchasing.

## Support Files

- `references/email-intel-scour-prompt.md` — Full Gemini prompt template with examples
- `references/email-routing-rules.md` — Value routing rules and subsystem integration details
- `scripts/sbos_email_monitor.py` — Email monitor service script
- `scripts/sbos_intel_scour.py` — Intel scour engine script
- `scripts/sbos_value_router.py` — Value router script
- `scripts/daily_report.sh` — 6:30am daily report script
