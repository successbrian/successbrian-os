# MSV Scraper Cloudflare Block Cooldown Pattern

## Pattern (Oct 14 CDT)

MSV scraper services (`verified-msv-scraper@N`) hit Cloudflare anti-bot detection after repeated requests. When blocked:

- Logs show: `🚫 Cloudflare blocked — resetting task to pending`
- Scraper enters **2400s (40-minute) cooldown** per block
- Blocks accumulate: `⏸️ Blocked cooldown: 2400s (block #20)`
- During cooldown: scraper service stays running but processes 0 records
- CPU/memory still consumed (scraper @1: 86.6M RAM, 15h48m CPU total)

## Operational Impact

- Scraper @1 (PID 31904) running 2 weeks+ but Cloudflare blocks frequently
- Each block wastes ~40 minutes of scraper uptime
- Multiple scrapers (@2-@12) running simultaneously — all face same Cloudflare threshold
- Service liveness (`systemctl status` shows active) ≠ task throughput

## Mitigation

- **Wait out cooldown** — automatic, no manual intervention needed
- **Rate-limit scraper concurrency** — fewer concurrent scrapers = fewer simultaneous blocks
- **Consider session/cookie rotation** — same session reused across requests may delay Cloudflare detection
- **Monitor block count** — if block count keeps climbing (not staying at same #), the cooldown/retry cycle is failing

## Verification

```bash
journalctl -u verified-msv-scraper@1.service --no-pager -n 20 --since '30 min ago' | grep -i 'cloudflare\|blocked\|cooldown'
```
