---
name: lead-tracking-infrastructure
description: "Build verifiable engagement tracking (opens, clicks, message sends) for lead campaigns — upgrade existing tables, pixel tracking, click redirects, Postgres views"
version: 2.0.0
category: devops
tags: [tracking, leads, oliabo, postgres, opens, clicks, verification, upgrade-existing]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Lead Tracking Infrastructure

Build robust, verifiable engagement tracking for lead campaigns.

**Core principle: database status flags lie. Event records in existing tables don't.**

**CRITICAL RULE: Upgrade existing systems. Never build parallel ones.**

## The Problem

A campaign database shows "5,662 invited" — but `last_processed_by` is NULL for all of them. Nobody actually sent anything. Zero opens tracked. Zero clicks tracked. Zero verification.

## Architecture — UPGRADE the existing tables

The ecosystem already has `public.email_recipients` with `sent_at`, `opened_at`, `clicked_at`, `open_count`, `click_count`. And `public.link_click_events` for individual click records. And `public.vw_lead_email_tracking` for dashboards.

**DO NOT create new tables.** Add columns to the existing ones:

```sql
-- Upgrade email_recipients for all outreach channels
ALTER TABLE public.email_recipients 
  ADD COLUMN agent_id TEXT,
  ADD COLUMN channel TEXT DEFAULT 'email' 
    CHECK (channel IN ('email', 'facebook', 'telegram', 'sms', 'other')),
  ADD COLUMN metadata JSONB DEFAULT '{}';

-- Make email nullable for non-email channels
ALTER TABLE public.email_recipients ALTER COLUMN email DROP NOT NULL;
```

The tracking service writes to `email_recipients` and `link_click_events` — no new tables. The dashboard is `SELECT * FROM public.vw_lead_email_tracking`.

## Tracking Endpoints (port 8090)

| Endpoint | What it does | Writes to |
|----------|-------------|-----------|
| `POST /api/send` | Agent records a message was actually sent | `email_recipients` (INSERT, status='sent') |
| `GET /o/{recipient_id}.gif` | Open tracking pixel | `email_recipients` (UPDATE opened_at, open_count) |
| `GET /c/{recipient_id}?url=X` | Click redirect | `email_recipients` (UPDATE clicked_at, click_count) + `link_click_events` (INSERT) |

## Gateway Integration

Gateways call the track CLI instead of raw HTTP:

```bash
# Record a send — returns recipient_id + tracked link
python3 /home/agents/workspace/track.py send --lead-id 42 --agent oliabo-edina --channel facebook

# Generate a tracked link for an existing recipient
python3 /home/agents/workspace/track.py link --recipient-id 5

# Check agent stats
python3 /home/agents/workspace/track.py status --agent oliabo-edina
```

## Verification Principle

The only proof an invite happened:
1. A row exists in `email_recipients` with `agent_id` set and `sent_at` not null
2. `opened_at` / `clicked_at` are populated by the tracking pixel/redirect
3. `link_click_events` has a matching entry for each click

Without these, assume nothing was sent. Status flags in `lead_scraper.oliabo_leads` are fiction.

### File-Based Lead Verification (e.g., Got Backup leads-found.md)
When working with file-based lead tracking (like Got Backup's `leads-found.md`), use these verification practices:

**Verify Individual Lead IDs (Recommended)**
Instead of relying on header totals (which can be inconsistent due to formatting), verify each lead ID individually:
```bash
# Extract IDs from your prospects file (JSON or other format)
PROSPECT_IDS="231351617 231351614 ..."  # or extract programmatically

# Check each ID appears in leads file
for id in $PROSPECT_IDS; do
    if ! grep -E "^\|\|+\s*$id\s*\||" /path/to/leads-found.md > /dev/null; then
        echo "ERROR: Lead ID $id not found in leads file"
        exit 1
    fi
done
echo "SUCCESS: All lead IDs verified"
```

**Counting Lead Entries (Accounting for Variable Formatting)**
To count actual lead entries in files with inconsistent formatting:
```bash
# Count lines that start with ||||| or more pipes, followed by a space, digits, space, |, **Name**
grep -E '^\|\|+\s*[0-9]+\s*\|\s*\*\*[^*]+?\*\*\s*\|' leads-found.md | wc -l
```

**Header Total Verification (Use with Caution)**
File headers may not match actual count due to inconsistent formatting. If verifying:
```bash
# Extract claimed total from header
HEADER_TOTAL=$(grep -o '\*\*Last updated:.*[0-9]\+ TOTAL LEADS' leads-found.md | grep -o '[0-9]\+ TOTAL LEADS' | grep -o '[0-9]\+')
ACTUAL_COUNT=$(grep -E '^\|\|+\s*[0-9]+\s*\|\s*\*\*[^*]+?\*\*\s*\|' leads-found.md | wc -l)

if [ "$HEADER_TOTAL" -ne "$ACTUAL_COUNT" ]; then
    echo "WARN: Header total ($HEADER_TOTAL) does not match lead line count ($ACTUAL_COUNT)"
    # This is often due to formatting inconsistencies, not missing data
    # Rely on individual ID verification instead
fi
```

**Verification Workflow**
1. Read current leads file state
2. Apply changes using safe methods (patch() or append-only)
3. Verify each lead ID appears in the file
4. Optionally check counts with awareness of formatting inconsistencies

## Verification-First Workflow (Sep 12 2026 discovery)

When a tracking pipeline shows zero engagement, the bug is often in the SENDER not the tracker. The verification-first pattern:

1. **Check if the tracking infrastructure is ACTUALLY running** (service status + endpoint probe)
2. **Read the sender code end-to-end** — look for: MIMEText(plain) vs multipart/alternative, whether open pixel `<img>` is embedded, whether links are wrapped in the click redirect, whether the tracker URL is public or localhost
3. **Test the handshake** — does the sender's `recipient_id` match the tracker's `email_recipients.id`? (Common bug: sender uses queue row id, tracker writes to `email_recipients` by a different sequence — the pixel and the UPDATE target different rows)
4. **Test with a mock** before touching production — run the sender against a mock tracker, verify pixel URL and click redirect point at the same recipient id

**Before assuming a tracking pipeline is broken, READ THE SENDER CODE — the infrastructure may exist but be disconnected from the send path.**

Example from Sep 12 2026: `outreach_sender.py` line 324 used `MIMEText(body, "plain")` — plain text emails carry no tracking pixel. 1,132 emails sent, 0 opens, 0 clicks, 0 bounces. The fix: `outreach_sender_tracked.py` — HTML multipart + open pixel + click-wrapped links + real recipient_id handshake (verified with mock tracker, 5/5 checks pass).

## Systemd Service

```
[Unit]
Description=Oliabo Outreach Tracking (email_recipients + link_click_events)
After=network.target postgresql.service

[Service]
Type=simple
User=successbrian
ExecStart=/usr/bin/python3 /home/agents/workspace/tracking_service.py --port 8090
Restart=always
RestartSec=5
Environment=PGPASSWORD=***

[Install]
WantedBy=multi-user.target
```

~13MB RAM. Uses Python stdlib `http.server` + `psycopg2`.

## References

- [`references/gotbackup-prospect-sources.md`](references/gotbackup-prospect-sources.md) — Prospect source catalog for Got Backup heartbeats: `lead_scraper.oliabo_leads` sources by profession, query patterns, contact quality ratings, and Got Backup fit rationale.
- [`references/outreach-sender.md`](references/outreach-sender.md) — Outreach sender canonical patterns.
- [`references/people-unified-ecosystem-central-integration.md`](references/people-unified-ecosystem-central-integration.md) — Cross-schema integration notes.

## Pitfalls

1. **UPGRADE EXISTING, DO NOT BUILD NEW.** Before creating any table, check if `public.email_recipients`, `public.link_click_events`, `public.vw_lead_email_tracking` already cover the need. They probably do. Add columns, don't create duplicates. Brian will call this out immediately.

2. **DON'T STEP ON OTHER AGENTS' DOMAINS.** Tracking infrastructure belongs to Altair. SENDING messages belongs to Oliabo Lead. Building a send pipeline is scope creep. Stay in your lane.

3. **FK constraints cause silent failures.** `email_recipients` references `public.leads` via FK, but Oliabo leads are in `lead_scraper.oliabo_leads`. Drop the FK or make `lead_id` an unconstrained integer. Ditto for `campaign_id` — provide a default "oliabo-outreach" campaign.

4. **`%` in LIKE clauses breaks psycopg2.** Use `%%@%%` when the query also has `%s` placeholders.

5. **DB status flags are fiction.** `status='invited'` means nothing if `email_recipients` has no matching row. **ALWAYS verify actual sending occurred** — don't trust pipeline/status fields alone. Example: In Sept 2026, 5 warm leads in `people_unified.people.invite_queue` showed `status='scheduled'` for 68+ days but had `sent_at=NULL`, meaning zero actual outreach happened. The fix was to directly update `sent_at` after confirming the lead details matched the intended recipients.

6. **successbrian user lacks DDL in some schemas.** The `successbrian` role can't create FKs referencing tables owned by `postgres`. Use plain INTEGER columns instead.
