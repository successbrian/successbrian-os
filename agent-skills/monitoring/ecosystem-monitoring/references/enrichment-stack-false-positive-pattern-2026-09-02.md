# Enrichment Stack False-Positive Pattern (2026-09-02)

## Summary
Lyra C26-C35 produced a CRITICAL alert chain claiming vera_enricher, thatsthem_scraper, and MSV Firefox workers were down. Investigation showed most alerts were detection artifacts, not actual outages.

## What Was Actually Running

| Component | Actual State | Lyra Said | Gap |
|-----------|-------------|-----------|-----|
| Vera Enricher | `vera_enricher.service` ACTIVE (PID 29624, 11.3MB) | "inactive" | Lyra probed `vera-enricher.service` (hyphen) instead of `vera_enricher.service` (underscore) |
| Enrichment Monolith | Raw Python process, cycles 345-350 completing every 5 min | "service down" | No systemd unit exists; Lyra only probes units |
| MSV Firefox | 0 workers (deliberately decommissioned Aug 8) | "activating L4" | Lyra matched personal Firefox tabs (`mailto:engineerprompt@gmail.com`, `snap/firefox`) |
| Thatsthem | Service file exists but NOT enabled/running | "inactive" | System unit, not user unit; never enabled for successbrian session |
| MSV Scraper | 1 Playwright Chromium instance (PID 15429) | expected 32 | Pool under-scaled; active path is `people_enricher/vera → people.people.msv_date` |

## Root Causes of False Positives

### 1. Unit Name Mismatch (Hyphen vs Underscore)
- **Actual**: `vera_enricher.service` (underscore, active)
- **Lyra probe**: `vera-enricher.service` (hyphen, dead since Aug 19)
- **Fix**: Check both naming variants. Remove dead variants after renames.

### 2. Process Without Systemd Unit
- `enrichment_monolith.py` runs as raw Python at `/home/successbrian/scripts/`
- Log file: `/home/successbrian/.openclaw/workspace/agents/enrichment-specialist/logs/enrichment_monolith.log`
- Health signal: recent cycle completions + `Holehe created: N` in last 5 min
- **Recommendation**: Wrap in systemd unit for monitor visibility

### 3. Personal Firefox Tabs vs MSV Workers
- `ps aux | grep firefox` showed personal tabs from Aug 30 (`mailto:engineerprompt@gmail.com`)
- MSV Firefox workers don't exist; deliberately decommissioned
- **Detection**: cmdline contains `snap/firefox` or `mailto:` = personal, not scraper

### 4. Thatsthem System vs User Unit
- `/etc/systemd/system/thatsthem-scraper.service` exists but `systemctl --user is-active thatsthem-scraper` returns not-found
- **Fix**: `sudo systemctl enable --now thatsthem-scraper.service` OR create user drop-in

### 5. MSV Scraper Pool Under-Scale
- Expected: 32 instances (8 verified + 20 legacy + 4 firefox)
- Actual: 1 Playwright Chromium instance
- Active MSV path: `people_enricher/vera → people.people.msv_date` writing ~400/hr
- Legacy `gamma_fleet.msv_queue` dead since Jun 22

## What Was Actually Broken

1. **Thatsthem scraper**: genuinely dead — service file exists but not running
2. **MSV Firefox workers**: genuinely dead — Cloudflare L4 wall, pool decommissioned
3. **MSV scraper pool**: under-scaled (1/32) — scaling gap, not outage
4. **MSV queue backlog**: 5.7M pending vs 105K completed (5% completion rate)
5. **Holehe backlog**: 426K pending

## Node Zero (100.118.196.66)
No enrichment services running at all. Completely dark from enrichment perspective.

## Enrichment Specialist Agent
Profile exists in agent graveyard (Aug 3, 8, 15 versions). Latest config.yaml points to Ollama Qwen 14b. Actual enrichment work done by `enrichment_monolith.py` as raw workspace process, NOT the Hermes profile. Agent profile dormant; monolith active.

## Diagnostic Checklist for Future Alerts

1. Check BOTH hyphen and underscore unit variants
2. Check for raw Python processes when unit probes fail
3. Distinguish personal browser tabs from scraper workers by cmdline
4. Correlate low scraper counts with `people.people.msv_date` throughput before declaring outage
5. Verify system vs user unit scope when `systemctl --user` returns not-found
