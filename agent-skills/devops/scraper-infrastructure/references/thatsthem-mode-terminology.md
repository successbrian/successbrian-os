# That's Them slow scraper — "Zero mode" vs "Alpha mode" terminology collision

## The confusion

`thatsthem_slow_scraper.py` uses "Alpha" and "Zero" as **STARTUP-DELAY mode** names, which collide with the physical node names (also "Alpha" and "Zero").

| Flag | Log line | Meaning |
|------|----------|---------|
| `--immediate` | `Zero mode — starting immediately` | No startup delay |
| (none) | `Alpha mode — waiting N minutes before starting...` | 60-min startup stagger |

These are DELAY modes, NOT node names. But the physical machines are *also* named Alpha (K11-Alpha) and Zero (srv1485029 Hostinger VPS).

## Why this matters for the watchdog

The watchdog restart command deliberately uses `--immediate`:

```bash
nohup python3 .../thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
```

So on the Alpha node, the log's first line reads `Zero mode — starting immediately`. This is CORRECT — not a misconfiguration. Since Alpha and Zero now have distinct public IPs, no stagger is needed; both scrape at 1 req/min simultaneously.

**Do NOT "fix" this by dropping `--immediate`** — that reintroduces the 60-min startup delay (the stagger's original purpose was to avoid both nodes hammering the same IP).

## Independent verification

- **Delay mode** = first line of the log (`Zero mode` = `--immediate`; `Alpha mode` = no flag).
- **Node** = `hostname` (or the SSH target you're on), unrelated to the delay-mode label.

## Watchdog check commands

```bash
pgrep -f thatsthem_slow_scraper
ps -o pid,ppid,etime,start,cmd -p <PID>   # uptime via ELAPSED
head -n 1 /home/successbrian/thatsthem_alpha.log   # mode
tail -n 5 /home/successbrian/thatsthem_alpha.log   # heartbeat freshness
```

Healthy signal: process present, ELAPSED growing, log heartbeat advancing (~2 min = 60s sleep + processing), and `No pending leads found` = genuinely drained backlog (not crashed).
