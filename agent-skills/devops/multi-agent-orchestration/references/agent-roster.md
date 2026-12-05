# Agent Roster — SuccessBrianOS

## Standing Mission Agents (24/7 cron + daemon)

| Profile | Role | Schedule | Read by |
|---------|------|----------|---------|
| `vera` | Enrichment pipeline owner | :00/:15/:30/:45 | Watchdog |
| `dead-mlm` | MLM lead hunter | :07/:22/:37/:52 | Gateway |
| `oliabo-followup` | Email engagement pipeline | :00/:15/:30/:45 | Watchdog |
| `deal-desk-web` | Deals site improver | :00/:15/:30/:45 | Watchdog |

## Kanban Worker Profiles (spawned on-demand)

| Profile | Purpose |
|---------|---------|
| `workerbee-1` | General research, scraping, building |
| `workerbee-2` | General research, scraping, building |
| `workerbee-3` | General research, scraping, building |
| `workerbee-4` | General research, scraping, building |

## Orchestrator

| Profile | Role | Schedule |
|---------|------|----------|
| `lyra` | Health monitor + kanban orchestrator + daily deep dive | 15-min checks + 7AM daily scan |

## 24/7 Background Daemons (not Hermes gateways)

| Daemon | Type | Pace | 
|--------|------|------|
| YouTube Scraper (150+ channels) | Python daemon | 30-min cycles |
| Maigret Enricher | Python daemon | ~2/min continuous |
| Deal-Desk (hardware deals) | Python daemon (5.6K LOC) | 15-min cycles, cycle #179+ |
| MSV Scraper (4x) | Systemd service | 24/7 |
| People Enricher (4x) | Systemd service | 24/7 |
| Social Finder (holehe) | Systemd service | 24/7 |
| Email Event Tracker | HTTP server (port 8089) | 24/7 |

## Other Profiles (existing, not actively managed)

altair, dealdesk, general-scout, gundry-followers, instagram-scraper, lead-enricher, monetizer, 
oliabo-atlanta, oliabo-chicago, oliabo-duluth, oliabo-edina, oliabo-mankato, oliabo-nashville, 
oliabo-rochester, oliabo-worthington, pc-refurbish, realesate, tax-liens, trading-bot, webinar-scout
