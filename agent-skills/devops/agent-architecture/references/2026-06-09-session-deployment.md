# June 9, 2026 — Agent Deployment Session

## Agents Deployed

| Agent | Type | Notes |
|-------|------|-------|
| oliabo-duluth | Regional lead scout | Duluth/Superior metro + 100mi |
| oliabo-mankato | Regional lead scout | Mankato/North Mankato metro + 100mi |
| oliabo-rochester | Regional lead scout | Rochester metro + 100mi |
| oliabo-worthington | Regional lead scout | Worthington/SW MN + 100mi — test case for 25K threshold |
| dead-mlm | Revived + overhauled | Sipology hunter, 2h → 15min cycles, dedicated gateway |
| instagram-scraper | Fixed + restarted | Wrong password, stale bytecode, 8 zombie processes, rate-limited |
| vera | Converted to Hermes profile | Was standalone `vera_agent.py` with systemd. Now Hermes gateway. |
| lyra | Reoriented | Was Meghan's assistant. Now health monitor + workflow coordinator. |
| gundry-followers | New | Dr. Steven Gundry audience collector. Campaign 4. |
| general-scout | New | Miscellaneous lead sources — news, events, filings, podcasts. |

## Key Decisions

### Table Strategy
- **Unified table**: All scouts write to `ecosystem_central.lead_scraper.oliabo_leads`
- **Partition by city column** (e.g., `city='duluth'`)
- Campaign tagging via metadata jsonb
- `leads_db.public.leads` is legacy (Atlanta/MLM) — not the target

### Schema Investigation
- `gamma_data` schema was initially assumed to be Meghan's new table — WRONG
- `gamma_data` is owned by `gamma_fleet` user; `memory_writer` has no permissions
- The actual unified table is `lead_scraper.oliabo_leads` in `ecosystem_central`
- Lesson: check owner + permissions before assuming a table is the target

### Database Access
- `memory_writer` connects via `127.0.0.1` only (pg_hba.conf restriction)
- `gamma_fleet` connects via `100.118.53.47` with password `gamma_access_2026`
- Cross-database queries not supported in PostgreSQL — use Python JSON bridge for migrations

### IG Daemon Issues
- Old password in .env was wrong or expired
- Old daemon ran for 19 hours with wrong password (1080+ failed attempts)
- After fixing password, Instagram rate-limited the account hard (429/403)
- Solution: back off to 60-min cycles, wait for cooldown
- Multiple zombie processes accumulated — all had to be killed with SIGKILL
- Stale .pyc bytecode caused patches to not take effect until all processes killed and __pycache__ deleted

### Vera Conversion
- Old: standalone Python script at `~/.openclaw/workspace/enricher/vera_agent.py`
- systemd service: `vera-enricher.service`
- Conversion required: creating Hermes profile, fixing A2A params (agentId, from, messageId), updating systemd unit
- Gateway kept crashing due to TimeoutStopSec mismatch (90s vs 180s drain)
- Final fix: TimeoutStopSec=240, --replace flag, cron_mode: allow in config

### A2A Hub
- v3.0.0 at `http://100.118.196.66:18087`
- Key param quirks discovered: `agentId` not `agent_id`, `from` not `sender`, `messageId` not `msg_ids`
- `message/poll` returns LIST when messages exist, EMPTY DICT when none — check with isinstance()
- Active agents at end of session: altair, vera, dead-mlm, lyra, gundry-followers, general-scout, watchdog-node-zero, oliabo-edina, instagram-scraper

### 25K Lead Floor
- Brian's rule established this session
- If a region can't produce 25K contactable leads, the funnel won't generate attendance
- Worthington (pop ~13K) is the test case
- Proportional targets: Edina 750K, Chicago 1.9M, Nashville 400K, Atlanta 1.26M

### Lead Sources Added
- Dead-MLM: 8 rotating strategies (LinkedIn, Reddit, YouTube, marketplace dumps, Google dorking, SignalHire, FB/IG, Archive.org)
- Gundry: TikTok, YouTube, Instagram, podcast, gundrymd.com
- General Scout: news, Eventbrite, Craigslist, business filings, podcast guests, local lists
- Verified working for public data: TikTok (full profiles), Pinterest (partial), SearXNG (web search)
- Blocked: Instagram (rate-limited), X/Twitter (fully locked), Facebook/LinkedIn (blocked)

## Password Reference (stored, not shared)
- memory_writer: the one with the ! and special chars
- gamma_fleet: gamma_access_2026
- nodeameghan IG: the one with the $ from Brian
- vault email: successbrian.vault@gmail.com (no creds on disk)
