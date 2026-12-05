# Fleet state — Aug 11, 2026 (Altair :30 probe)

Supersedes the Aug 8 "19 total processes" snapshot in the main SKILL.md.

## Inventory

`systemctl list-units --all | grep -i msv` → **8 active systemd units**:
- `msv-scraper@1-4.service` (Chromium)
- `msv-firefox@1-4.service` (Firefox)

PLUS **4 bare procs NOT unit-managed**:
`python3 /home/people_enricher/scrapers/msv/verified_msv_scraper.py --id 1..4`
(started 07:37:59, ~0.2% CPU each = idle/cooldown loops).

The `verified_msv_scraper.py` variant is the newest attempt (undocumented in SKILL.md) — also not producing.

## Throughput (public.pipeline_throughput in ecosystem_central)

- ~450K pending, 13/hr vs 2,708/hr target, Cloudflare-blocked
- Signature: `CF: 1817/8002 | Hits: 1028 | Not found: 5157`

## Kill mechanics — critical pitfall

- **Unit PIDs AUTO-RESTART**: observed staggered restart cluster 08:38:36-08:38:52 (Restart=always).
  Killing bare PIDs is futile — systemd respawns them.
- Real kill: `systemctl stop msv-scraper@1 msv-scraper@2 msv-scraper@3 msv-scraper@4 msv-firefox@1 msv-firefox@2 msv-firefox@3 msv-firefox@4` — needs root; cron gets "Interactive authentication required".
- **Cron can only REPORT the kill decision; execution needs Brian approval + a root-capable path.**
- Scrapers burn ~0.2% CPU each — NOT the load problem (load 39 at 09:34 driven by llama-server 545% + 20 holehe workers).
