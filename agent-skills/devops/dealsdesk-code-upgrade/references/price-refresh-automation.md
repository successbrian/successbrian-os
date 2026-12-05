# Price Refresh Automation

## Overview

Automated price freshness checking and updating system. Runs every 6 hours via systemd timer.

## Components

| Component | Path | Purpose |
|-----------|------|---------|
| `price_refresh.py` | `/home/dealsdesk/scripts/price_refresh.py` | Staleness checker and updater |
| `price-refresh.service` | `/etc/systemd/system/price-refresh.service` | systemd service |
| `price-refresh.timer` | `/etc/systemd/system/price-refresh.timer` | Triggers every 6 hours |

## How It Works

1. Timer triggers service every 6 hours (00:00, 06:00, 12:00, 18:00)
2. Service runs `price_refresh.py`
3. Script checks all prices in `price_history` and `platform_components`
4. Prices >7 days old are flagged for refresh
5. Script queries retail sources (Newegg, Amazon, eBay) for current pricing
6. Fresh prices are inserted into `price_history`
7. All actions logged to `system_operations_log`

## Key Functions

- `get_stale_prices()` — queries `price_history` for prices older than 7 days
- `get_stale_components()` — queries `platform_components` for component prices older than 7 days
- `refresh_price(item_name, source)` — refreshes a single price from verified retail sources
- `refresh_component_price(platform_name, component_name, source)` — refreshes a component price

## Calculator Integration

All calculators call `check_price_freshness()` before using any price:

```python
from arbitrage_engine import check_price_freshness

is_fresh, stale = check_price_freshness()
if not is_fresh:
    # Prices are stale — refresh was triggered
    # Calculator should block or wait for refresh
    return 0.0
```

## Verification Commands

```bash
# Check timer status
systemctl status price-refresh.timer

# Check if service ran successfully
journalctl -u price-refresh.service --since "6 hours ago"

# Check for stale prices
psql -U successbrian -d ecosystem_central -c "
    SELECT item_name, price, source, checked_at
    FROM price_history
    WHERE checked_at < NOW() - INTERVAL '7 days'
    ORDER BY checked_at ASC;
"

# Run refresh manually
python3 /home/dealsdesk/scripts/price_refresh.py
```

## Pitfalls

1. **PID file lock** — the price_refresh.py script must not conflict with the dealsdesk_agent PID lock at `~/.hermes/profiles/altair/dealsdesk_agent.pid`
2. **Permission errors** — the script runs as `successbrian` user, must have DB access
3. **Stale prices blocking calculations** — if the refresh fails, calculators return 0.0 and block — this is intentional, not a bug
4. **Timer not enabled** — always verify with `systemctl is-enabled price-refresh.timer`
5. **PID lock directory must be writable** — use `~/.hermes/profiles/altair/` not `/var/run/` which is root-owned
6. **NYA Food Drive time** — confirmed at 12:00 noon (not 11am), 2nd Wednesday of each month
7. **Bountiful Harvest** — a location for manual scheduling, not a food program; schedule is unverified, needs Brian's confirmation