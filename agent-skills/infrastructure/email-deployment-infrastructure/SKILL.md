---
name: email-deployment-infrastructure
description: Email tracking deployment with systemd PostgreSQL Tailscale.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Email Deployment Infrastructure

Deploy tracked email outreach systems: tracking daemon, sender service, PostgreSQL schema resolution, and public URL exposure via Tailscale funnel.

## When to Use

- Setting up or debugging email tracking infrastructure (open pixels, click redirects)
- Deploying outreach sender services with PostgreSQL backends
- Exposing local HTTP services (tracking endpoints) publicly for email clients to reach
- Troubleshooting psycopg2 schema resolution when tables live in non-public schemas

## Key Patterns

### 1. PostgreSQL search_path Trap (CRITICAL)

When tables live in a non-public schema (e.g. outreach.queue, outreach.campaigns), psycopg2 CANNOT accept search_path as a DSN connection option. This fails:

```python
psycopg2.connect("host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432 search_path=outreach,public")
# Error: invalid dsn: invalid connection option "search_path"
```

Fix: Set search_path at the database level, not the connection string:

```sql
ALTER DATABASE ecosystem_central SET search_path = outreach, public;
```

Then all connections from any user default to the outreach schema, and SELECT FROM outreach.queue works without schema qualification.

### 2. Systemd Service Deployment

Two services work together:

**Tracking Service** (/etc/systemd/system/email-tracking.service):
- Runs tracking_service.py from /home/agents/workspace/
- Listens on 0.0.0.0:8090
- Updates public.email_recipients (open pixel) and public.link_click_events (click redirect)
- Must run before sender service (dependency in [Unit])

**Outreach Sender** (/etc/systemd/system/outreach-sender.service):
- Runs outreach_sender_tracked.py from /home/successbrian/scripts/
- Reads from outreach.queue in ecosystem_central
- Sends via Gmail SMTP with HTML+tracking
- Updates outreach.queue status (sent/error) and people.emails send_count
- Uses track_conn() (ecosystem_central), NOT leads_conn() (people_unified) for queue updates

Critical: The sender uses track_conn() for ALL database writes in send_due() - both the UPDATE on outreach.queue and people.emails - because outreach.queue lives in ecosystem_central, not people_unified.

### 3. Public URL via Tailscale Funnel

Email clients must reach the tracking pixel and click redirect. Use Tailscale Funnel:

```bash
sudo tailscale funnel 8090
curl https://k11-alpha.tail957751.ts.net:8090/health
curl https://k11-alpha.tail957751.ts.net:8090/o/1.gif  # should return GIF89a
```

Set TRACKER_PUBLIC_URL to the funnel URL (NOT http://127.0.0.1:8090).

### 4. Environment Variables for Sender Service

All DSN and config values go in the systemd [Service] Environment= block. Use simple DSNs without search_path:

```ini
Environment="ECOSYSTEM_CENTRAL_DSN=host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432"
Environment="PEOPLE_UNIFIED_DSN=host=localhost dbname=people_unified user=successbrian password=postgres port=5432"
Environment="TRACKER_PUBLIC_URL=https://k11-alpha.tail957751.ts.net/tracking"
```

## Verification Checklist

- Tracking service responds at /health with {"status":"ok"}
- Pixel endpoint returns GIF89a bytes
- Sender dry-run shows [dry-run] markers, no SMTP calls
- outreach.queue accessible via track_conn() (ecosystem_central)
- people.emails accessible via leads_conn() (people_unified)
- ALTER DATABASE search_path set correctly
- Tailscale funnel URL reachable externally
- Services enabled: systemctl is-enabled email-tracking outreach-sender

## Common Pitfalls

| Problem | Cause | Fix |
|---------|-------|-----|
| invalid dsn: invalid connection option search_path | Putting search_path in psycopg2 DSN | Use ALTER DATABASE db SET search_path = schema, public; |
| relation outreach.queue does not exist | Database default search_path is "$user", public | Set search_path at DB level, or use explicit schema qualifier |
| relation people.emails does not exist | Sender using track_conn instead of leads_conn | Use leads_conn (people_unified) for people.emails reads; track_conn (ecosystem_central) for outreach.* writes |
| Tracking pixel never fires | TRACKER_PUBLIC_URL is localhost | Set to Tailscale funnel URL that recipients can reach |
| Service starts but no emails sent | Campaign status != active | Update campaign: UPDATE outreach.campaigns SET status=active WHERE id=1; |
| 127.0.0.1 invisible to recipients | Pixel/redirect URL inside HTML | Use Tailscale funnel or reverse proxy for TRACKER_PUBLIC_URL |

## Prerequisites

- PostgreSQL with ecosystem_central and people_unified databases
- outreach schema in ecosystem_central with campaigns, queue, events, suppression tables
- Tracking service running on port 8090
- Tailscale installed with funnel capability
- SMTP credentials for sending (Gmail or equivalent)