# Lyra Cycle Service Down Pattern (Nov 25 2026)

## Symptoms
- `systemctl is-active lyra-cycle` returns `inactive`
- KB entries spike: `service_down`, `pipeline_zero_output`, `kpi_critical`, `pipeline_stall`
- All MSV scrapers (9, 10, 11, 12) also inactive
- Agent dreams stop appearing (0 dreams in 24h)
- KB entries accumulate unread

## Root Cause Chain
```
Lyra down → MSV scrapers down → pipeline zero throughput → enrichment blocked → no agent dreams
```

## Diagnosis Order
1. `systemctl is-active lyra-cycle` — confirms Lyra is inactive
2. `journalctl -u lyra-cycle -n 50` — check crash logs
3. `systemctl is-active verified-msv-scraper@9` through `@12` — confirm scrapers down
4. Check `successbrian_os.v4pro_balance_history` — if `available=false`, V4Pro is also a blocker

## Fix
1. Restart Lyra: `systemctl restart lyra-cycle`
2. Wait 2-3 minutes
3. Restart scrapers: `systemctl restart verified-msv-scraper@{9,10,11,12}`
4. Verify: `systemctl is-active lyra-cycle` + check KB for new entries
5. Check V4Pro: `SELECT available, usd FROM successbrian_os.v4pro_balance_history ORDER BY id DESC LIMIT 1`

## Recurrence
- First confirmed Nov 25 2026
- Lyra is the ecosystem watchdog — when it's down, monitoring blind spot
- KB entries continue (54/24h normal rate) but they're Lyra's own self-reports
- No independent watchdog over Lyra itself

## KB Entry Pattern
When Lyra is up, it self-reports:
```
source: lyra
target: all / altair / oliabo-lead
urgency: critical (service_down, kpi_critical, pipeline_zero_output)
message: "[Lyra C{N}] service_down(5) | pipeline_stall(3) | backlog_warning(5)..."
```

When Lyra is down, these entries STOP — which is the signal that it's down.
