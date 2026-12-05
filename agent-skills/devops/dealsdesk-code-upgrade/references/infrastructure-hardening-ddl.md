# Infrastructure Hardening DDL Patterns

PostgreSQL DDL definitions for DealsDesk infrastructure hardening.

## 1. Composite Indexes for Hot-Path Queries

```sql
-- deal_pipeline: speed up scan_cycle queries by status + date
CREATE INDEX IF NOT EXISTS idx_deal_pipeline_status_created
    ON deal_pipeline (status, created_at DESC);

-- deal_pipeline: speed up price-based queries
CREATE INDEX IF NOT EXISTS idx_deal_pipeline_price
    ON deal_pipeline (price DESC);

-- vendor_discovery: speed up discovery queries by status + date
CREATE INDEX IF NOT EXISTS idx_vendor_discovery_status_created
    ON vendor_discovery (status, created_at DESC);

-- vendor_discovery: speed up source-based queries
CREATE INDEX IF NOT EXISTS idx_vendor_discovery_source
    ON vendor_discovery (source);

-- arbitrage_opportunities: speed up recommendation queries
CREATE INDEX IF NOT EXISTS idx_arbitrage_recommended
    ON arbitrage_opportunities (recommended_action, net_margin_pct DESC);

-- vendor_scorecard: speed up trust tier queries
CREATE INDEX IF NOT EXISTS idx_vendor_scorecard_tier
    ON vendor_scorecard (trust_tier, reliability_score DESC);

-- platform_price_history: speed up daily price tracking
CREATE INDEX IF NOT EXISTS idx_platform_price_history_platform_date
    ON platform_price_history (platform_name, checked_at DESC);

-- price_history: speed up price trend queries
CREATE INDEX IF NOT EXISTS idx_price_history_item_date
    ON price_history (item_name, checked_at DESC);

-- system_operations_log: speed up audit queries by severity + date
CREATE INDEX IF NOT EXISTS idx_system_log_severity_created
    ON system_operations_log (severity, created_at DESC);
```

## 2. Unique Constraints for Deduplication

```sql
-- deal_pipeline: prevent duplicate listings (platform + listing_id)
ALTER TABLE deal_pipeline
    ADD CONSTRAINT uq_deal_pipeline_listing
    UNIQUE (platform, listing_id);

-- vendor_discovery: prevent duplicate discoveries
ALTER TABLE vendor_discovery
    ADD CONSTRAINT uq_vendor_discovery_source_query
    UNIQUE (source, search_query, DATE(created_at));

-- arbitrage_opportunities: prevent duplicate opportunities
ALTER TABLE arbitrage_opportunities
    ADD CONSTRAINT uq_arbitrage_opportunity
    UNIQUE (item_group, buy_channel, sell_channel, buy_price, sell_price);

-- vendor_scorecard: one score per vendor
ALTER TABLE vendor_scorecard
    ADD CONSTRAINT uq_vendor_scorecard_vendor
    UNIQUE (vendor_name);
```

## 3. ON CONFLICT DO UPDATE for Upsert Behavior

```sql
-- deal_pipeline upsert
INSERT INTO deal_pipeline (platform, listing_id, title, price, source, status, created_at)
VALUES (%s, %s, %s, %s, %s, %s, NOW())
ON CONFLICT (platform, listing_id)
DO UPDATE SET price = EXCLUDED.price, status = 'updated', updated_at = NOW();

-- vendor_discovery upsert
INSERT INTO vendor_discovery (source, search_query, top_results, status, created_at)
VALUES (%s, %s, %s, %s, NOW())
ON CONFLICT (source, search_query, DATE(created_at))
DO UPDATE SET top_results = EXCLUDED.top_results, status = 'updated', updated_at = NOW();

-- platform_price_history upsert
INSERT INTO platform_price_history (platform_name, price, source, price_64gb_model, price_32gb_model, checked_at)
VALUES (%s, %s, %s, %s, %s, NOW())
ON CONFLICT (platform_name, DATE(checked_at))
DO UPDATE SET price = EXCLUDED.price, price_64gb_model = EXCLUDED.price_64gb_model, price_32gb_model = EXCLUDED.price_32gb_model;
```

## 4. Table Partitioning for system_operations_log

```sql
-- Create partitioned table
CREATE TABLE IF NOT EXISTS system_operations_log (
    id SERIAL,
    timestamp TIMESTAMP DEFAULT NOW(),
    level VARCHAR(10),
    source VARCHAR(100),
    message TEXT,
    details JSONB,
    created_at TIMESTAMP DEFAULT NOW()
) PARTITION BY RANGE (created_at);

-- Create partitions for current and future months
CREATE TABLE IF NOT EXISTS system_operations_log_2026_07
    PARTITION OF system_operations_log
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');

CREATE TABLE IF NOT EXISTS system_operations_log_2026_08
    PARTITION OF system_operations_log
    FOR VALUES FROM ('2026-08-01') TO ('2026-09-01');

CREATE TABLE IF NOT EXISTS system_operations_log_2026_09
    PARTITION OF system_operations_log
    FOR VALUES FROM ('2026-09-01') TO ('2026-10-01');
```

## 5. Auto-Create Next Month's Partition

```sql
CREATE OR REPLACE FUNCTION create_next_month_partition()
RETURNS void AS $$
DECLARE
    next_month DATE;
    partition_name TEXT;
    start_date TEXT;
    end_date TEXT;
BEGIN
    next_month := date_trunc('month', NOW() + INTERVAL '2 months');
    partition_name := 'system_operations_log_' || TO_CHAR(next_month, 'YYYY_MM');
    start_date := TO_CHAR(next_month, 'YYYY-MM-01');
    end_date := TO_CHAR(next_month + INTERVAL '1 month', 'YYYY-MM-01');

    EXECUTE format(
        'CREATE TABLE IF NOT EXISTS %I PARTITION OF system_operations_log FOR VALUES FROM (%L) TO (%L)',
        partition_name, start_date, end_date
    );
END;
$$ LANGUAGE plpgsql;
```

## 6. Cron Lock Directory Setup

```bash
mkdir -p /home/dealsdesk/locks
```

## 7. Flock-Based Cron Entries

```
# Heavy scripts get flock locks
0 */6 * * * flock -n /home/dealsdesk/locks/vendor_discovery.lock cd /home/dealsdesk && PYTHONPATH=/home/dealsdesk/scripts python3 scripts/daily_vendor_discovery.py --run
0 */2 * * * flock -n /home/dealsdesk/locks/deep_audit.lock /home/dealsdesk/scripts/deep_audit.sh
0 */4 * * * flock -n /home/dealsdesk/locks/health_audit.lock cd /home/dealsdesk && PYTHONPATH=/home/dealsdesk/scripts python3 -c "from system_health_auditor import run_system_health_audit; run_system_health_audit()"

# Lightweight scripts don't need locks
*/30 * * * * /home/dealsdesk/scripts/heartbeat_monitor.sh
0 8 * * * cd /home/dealsdesk && PYTHONPATH=/home/dealsdesk python3 scripts/price_trackers/platform_price_tracker.py --run
0 8 * * 0 cd /home/dealsdesk && PYTHONPATH=/home/dealsdesk python3 scripts/weekly_vendor_health_check.py --run
0 6 * * 1 cd /home/dealsdesk && PYTHONPATH=/home/dealsdesk python3 scripts/price_trackers/weekly_price_verification.py --run
```

## 8. Alert Hysteresis Configuration

```python
HYSTERESIS_COOLDOWN_HOURS = 24  # Don't re-alert within 24 hours

DIP_ALERT_THRESHOLDS = {
    "EVO-X1 64GB": {"buy_below": 1300.00, "alert_below": 1200.00},
    "EVO-X1 32GB": {"buy_below": 1000.00, "alert_below": None},
    "EVO-X2": {"buy_below": 3200.00, "alert_below": None},
    "K11/K12": {"buy_below": 450.00, "alert_below": None},
}
```

## 9. Proxy Rotation Configuration

```python
PROXY_POOL = [
    None,  # Direct fallback
    # Add residential proxies here when available
    # Format: "http://user:pass@host:port" or "socks5://user:pass@host:port"
]

REQUEST_HEADERS = {
    "User-Agent": random.choice([
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
    ]),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}
```

## 10. Transaction-Wrapped DIDS Capital Reservation

```python
def execute_dids_with_transaction(item):
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        dids_score = calculate_dids_score(item)
        if dids_score >= STEAL_THRESHOLD:
            cur.execute("INSERT INTO capital_reservations (item_id, amount, status, created_at) VALUES (%s, %s, 'reserved', NOW())", (item.get("id"), item.get("price")))
        cur.execute("INSERT INTO deal_pipeline (platform, listing_id, title, price, source, status, created_at) VALUES (%s, %s, %s, %s, %s, 'steal', NOW()) ON CONFLICT (platform, listing_id) DO UPDATE SET status = 'steal', updated_at = NOW()", (item.get("platform"), item.get("listing_id"), item.get("title"), item.get("price"), item.get("source")))
        conn.commit()
        send_telegram_alert(f"STEAL find: {item.get('title')} at {item.get('price')}")
        return {"success": True, "dids_score": dids_score, "reserved": dids_score >= STEAL_THRESHOLD}
    except Exception as e:
        if conn: conn.rollback()
        log_to_db("ERROR", "daily_vendor_discovery", f"DIDS transaction failed: {e}")
        if conn and dids_score >= STEAL_THRESHOLD:
            send_telegram_alert(f"ORPHANED RESERVATION: DIDS score {dids_score} — transaction rolled back. Manual review needed.")
        return {"success": False, "error": str(e)}
    finally:
        if conn: conn.close()
```