# MSV Scraper Fleet Deployment (Jun 13 2026)

## Architecture

32 scrapers across 2 machines, all reading/writing `people_unified` directly. No Redis, no middleware.

## Machine Layout

### Alpha (K11-Alpha, Comcast residential)
- **6x Chromium** — `msv_scraper.py`, started via `start_msv_scrapers.sh`
- **10x Firefox** — `msv_scraper_firefox.py`, started via `start_alpha_ff_scrapers.sh`
- DB: Unix socket at `/var/run/postgresql`, user `successbrian`
- Chromium binary: `/home/successbrian/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome`
- Firefox binary: `/home/successbrian/.cache/ms-playwright/firefox-1509/firefox/firefox`
- BATCH_SIZE: 5 (Chromium) / 3 (Firefox)
- Delay: random 4-6s

### Zero (Hostinger VPS, 100.118.196.66)
- **10x Firefox** — `msv_scraper_zero.py`
- **6x Chromium** — `msv_scraper_zero_cr.py`
- DB: Tailscale `100.118.53.47:5432`, user `successbrian`
- Firefox binary: `/root/.cache/ms-playwright/firefox-1511/firefox/firefox`
- Chromium binary: `/root/.cache/ms-playwright/chromium-1217/chrome-linux64/chrome`
- BATCH_SIZE: 3 for both
- Delay: random 4-6s

## Deployment Steps (New Machine)

1. Copy scraper: `scp msv_scraper.py root@<ip>:~/msv_scraper_<variant>.py`
2. Patch DB_DSN to Tailscale IP (or Unix socket for local machine)
3. Patch BROWSER_DIR to target's Playwright cache path
4. Patch DAEMON_NAME to be unique per machine/variant
5. Patch BATCH_SIZE (3 for Firefox, 5 for Chromium)
6. Install Playwright deps: `python3 -m playwright install-deps <browser>`
7. Start: `nohup python3 msv_scraper_<variant>.py --id=<unique-name> > /tmp/scraper.log 2>&1 &`

## Kill/Reload

```bash
# Kill all scrapers reliably
ps aux | grep msv_scraper | awk '{print $2}' | while read pid; do kill -9 $pid; done

# Wait 3s, then re-run startup scripts
```

Simple `pkill -f msv_scraper` often misses detached nohup children. The ps+while loop catches everything.

## Startup Scripts (Alpha)

- `/home/successbrian/.hermes/profiles/altair/scripts/start_msv_scrapers.sh` — starts 4 Chromium (needs update to 6)
- `/home/successbrian/.hermes/profiles/altair/scripts/start_alpha_ff_scrapers.sh` — starts 10 Firefox

## Startup Scripts (Zero)

- `/root/start_zero_scrapers.sh` — kills old + starts 10 Firefox
- `/root/start_zero_cr_scrapers.sh` — kills old + starts 6 Chromium
- `/root/restart_zero.sh` — kills all + restarts both

## Browser Installs

- Alpha Chromium: v1208 at `~/.cache/ms-playwright/chromium-1208/`
- Alpha Firefox: v1509 at `~/.cache/ms-playwright/firefox-1509/`
- Zero Chromium: v1217 at `~/.cache/ms-playwright/chromium-1217/`
- Zero Firefox: v1511 at `~/.cache/ms-playwright/firefox-1511/`

Patched config values:
```
sed -i 's|BROWSER_DIR = "...|BROWSER_DIR = "<new-path>"|' msv_scraper.py
sed -i 's|DB_DSN = "...|DB_DSN = "host=<new-host> dbname=people_unified user=successbrian"|' msv_scraper.py
sed -i 's|DAEMON_NAME = "...|DAEMON_NAME = "<machine>-<browser>-scraper"|' msv_scraper.py
sed -i 's|BATCH_SIZE = 5|BATCH_SIZE = 3|' msv_scraper.py
sed -i 's|p.chromium.launch(|p.firefox.launch(|' msv_scraper.py
```
