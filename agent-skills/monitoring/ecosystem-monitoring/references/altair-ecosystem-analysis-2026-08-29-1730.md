# Ecosystem Analysis — Aug 29, 17:30 CDT (5:30 PM)

## :30 Past Hour Health Check

### DealsDesk
- **Outbox entries (24h)**: 2 (daily reports at 03:55 and 13:33)
- **marketplace_listings (24h)**: 2,871 new entries (last_seen 16:04) — ACTIVE
- **STEAL entries (24h)**: 146 (sources: ebay_typo_sniper 108, ebay 27, eBay Browse API 18, jawa.gg 13, Public Surplus 10, liquidationelite 8, eBay 4, craigslist 3, ebay_typo_sniper_test 1)
- **SNATCH entries (24h)**: 144
- **deal_pipeline (24h)**: 2 entries (gap — 2 vs 2,871 listings)
- **daily_deal_metrics table**: Does NOT exist in ecosystem_central
- **Daily report claim**: "0 steal/insane tier" — TIMING ARTIFACT (report at 13:33 ran before steal classification; steal entries have last_seen up to 13:45)
- **Gateway**: PID 27300 running (dealsdesk gateway)
- **deal_api.py**: PID 46843 running (since Aug 27)

### successbrian-svc
- **Status**: Active (PID 46429, running 1d19h)
- **Telegram messages delivered (1h)**: 251
- **Queued to Redis (1h)**: 120
- **Unpicked (1h)**: 0
- **Redis queue depth**: 0 (healthy)

### pg_to_redis_outbox_bridge
- **Process**: PID 51313 running (background python3, NOT systemd service)
- **systemd check**: `systemctl status pg-to-redis-outbox-bridge` → "Unit not found" (NORMAL)
- **Also running**: PID 51292 (bash wrapper)

### Meghan
- **Outbox entries (24h)**: 8,609 (extremely active)
- **Last activity**: 17:30:42 (seconds ago)
- **Dual process**: PID 43416 (meghan_alpha_kilocode.py, was 37349 — restarted) + PID 45857 (meghan_alpha.py, original)

### AnythingLLM
- **Port 3001 /api/health**: HTTP 200
- **Port 3001 /api/ping**: `{"online":true}`

### Resources
- **Disk**: 83% (301G free / 1.8T)
- **Memory**: 13Gi used, 76Gi available (90Gi total)
- **Load avg**: 13.98 (postgres autovacuum/SELECT on people_unified)
- **Failed systemd services**: 0

### Agent distribution (24h)
- meghan-alpha: 8,609
- altair: 97
- dealsdesk: 2

### Errors/warnings in dealsdesk log
- Terminal tool NoneType errors (agent tool execution warnings)
- web_extract DuckDuckGo backend limitation (can't extract, only search)
- SQLite WAL bug warning (journal_mode=DELETE used as safety)

## Redis Push Summary
Pushed 3 messages to `successbrian:outbox`:
1. Priority 2: Ecosystem health analysis
2. Priority 3: Q1 — Meghan dual-process (kill kilocode?)
3. Priority 3: Q2 — Deal pipeline gap (fix agent vs timing issue?)
