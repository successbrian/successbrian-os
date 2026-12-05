# Zero VPS Monitoring Setup

## Tools Installed

```bash
apt-get install -y vnstat lm-sensors
```

- **vnstat** — bandwidth monitoring (monthly totals, 5-min averages, real-time rate)
- **lm-sensors** — CPU temperature reading

## Monitoring Script

Located at `/home/successbrian/.hermes/profiles/altair/scripts/zero_monitor.py` on Alpha (connects via SSH to Zero).

Collects:
- **Bandwidth monthly** — RX/TX in GB from vnstat
- **Bandwidth current rate** — kbps from vnstat 5-min averages
- **CPU load** — /proc/loadavg (1/5/15 min averages)
- **CPU cores** — nproc
- **Memory** — free -b (total, available, used %)
- **Disk** — df -BG / (total, used, used %)
- **Temperature** — /sys/class/thermal/thermal_zone*/temp, fallback to lm-sensors
- **Uptime** — /proc/uptime
- **Process counts** — total + scraper-specific (pgrep -c -f scraper)
- **Alerts** — disk > 80%, memory > 80%, load > cores×1.5, temp > 80°C

Output: JSON to stdout.

```bash
python3 /home/successbrian/.hermes/profiles/altair/scripts/zero_monitor.py
```

## Vera Cron Job

Vera runs the monitor every hour via Hermes cron:

```
Name: vera-zero-monitor
Profile: vera
Schedule: 0 * * * *
Prompt: Run zero_monitor.py, read JSON output, report system health
```

Vera reports:
- If healthy: "Zero healthy" with key numbers
- If alerting: describe the issue clearly
- Bandwidth trend vs last check

## Bandwidth Projections

| Service | Monthly bandwidth |
|---------|-----------------|
| MSV scrapers (16 FF + 6 Cr) | ~90-100 GB/month |
| Holehe + Maigret (ongoing) | ~7-10 GB/month |
| Total Zero | ~100-110 GB/month |

Hostinger 1TB cap: ~10-11% utilization.

## Known Measurements

- **Holehe per check:** ~500 KB (121 HTTP requests to social/service sites)
- **Maigret per check:** ~250 KB (50 profile lookups on top sites)
- **Combined per person:** ~750 KB
- **Initial 45K email backlog:** ~17 GB per machine (split Alpha + Zero)
- **MSV scraper (per instance):** ~5-6 GB/month

## Temperature Reference

- Normal range: 40-65°C
- Warning: >75°C
- Critical: >85°C
- Zero (Hostinger VPS): typically stays under 65°C in normal operation
