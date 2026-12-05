# Price Refresh Systemd Files

## price-refresh.service

```ini
[Unit]
Description=Price Refresh — automated staleness check and update
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /home/dealsdesk/scripts/price_refresh.py
WorkingDirectory=/home/dealsdesk
Environment=PYTHONUNBUFFERED=1
User=successbrian
StandardOutput=journal
StandardError=journal
```

## price-refresh.timer

```ini
[Unit]
Description=Price Refresh — every 6 hours

[Timer]
OnCalendar=*-*-* 00,06,12,18:00:00
RandomizedDelaySec=300
Persistent=true

[Install]
WantedBy=timers.target
```

## Setup Commands

```bash
sudo systemctl daemon-reload
sudo systemctl enable price-refresh.timer
sudo systemctl start price-refresh.timer
sudo systemctl status price-refresh.timer
```

## price_refresh.py

Location: `/home/dealsdesk/scripts/price_refresh.py`

Checks all prices in `price_history` and `platform_components` for staleness (>7 days). Stale prices trigger an automatic update routine that queries retail sources (Newegg, Amazon, eBay) and inserts fresh rows into `price_history`.

## Staleness Enforcement

All calculators (arbitrage_engine, cross_channel_comparator, platform_price_tracker) must call `check_price_freshness()` before using any price. If prices are stale, the calculator blocks and triggers an automatic refresh. If refresh fails, the calculator returns 0.0 and logs the error — no bad data ever gets through.

## Verification

```bash
# Check if the timer is active
systemctl is-active price-refresh.timer
# Should return "active"

# Run the refresh manually
python3 /home/dealsdesk/scripts/price_refresh.py
# Should report stale count and refresh results

# Check for stale prices in DB
psql -U successbrian -d ecosystem_central -c "
    SELECT item_name, price, source, checked_at
    FROM price_history
    WHERE checked_at < NOW() - INTERVAL '7 days'
    ORDER BY checked_at ASC;
"
# Should return 0 rows after a successful refresh
```