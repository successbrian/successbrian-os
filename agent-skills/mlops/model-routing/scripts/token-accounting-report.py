#!/usr/bin/env python3
"""
Monthly token accounting and cost allocation report generator.
Reads from PostgreSQL token_usage tables, generates per-agent reports.
"""

import os
import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from decimal import Decimal

import psycopg2
from psycopg2.extras import RealDictCursor

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

def get_connection():
    """Get PostgreSQL connection from environment."""
    return psycopg2.connect(
        host=os.getenv("PG_HOST", "127.0.0.1"),
        port=int(os.getenv("PG_PORT", "5432")),
        user=os.getenv("PG_USER", "gamma_fleet"),
        password=os.getenv("PG_PASS", "gamma_access_2026"),
        dbname=os.getenv("PG_DB", "leads_db"),
        cursor_factory=RealDictCursor
    )

def ensure_tables(conn):
    """Create token usage tables if they don't exist."""
    with conn.cursor() as cur:
        # Daily granularity
        cur.execute("""
            CREATE TABLE IF NOT EXISTS token_usage_daily (
                id BIGSERIAL PRIMARY KEY,
                agent_id VARCHAR(64) NOT NULL,
                tier VARCHAR(16) NOT NULL,  -- tier_a, tier_b
                model VARCHAR(128) NOT NULL,
                provider VARCHAR(64) NOT NULL,
                date DATE NOT NULL,
                prompt_tokens BIGINT DEFAULT 0,
                completion_tokens BIGINT DEFAULT 0,
                total_tokens BIGINT DEFAULT 0,
                request_count INT DEFAULT 0,
                cost_usd NUMERIC(12, 6) DEFAULT 0,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                UNIQUE(agent_id, model, provider, date)
            )
        """)
        
        # Monthly rollup
        cur.execute("""
            CREATE TABLE IF NOT EXISTS token_usage_monthly (
                id BIGSERIAL PRIMARY KEY,
                agent_id VARCHAR(64) NOT NULL,
                tier VARCHAR(16) NOT NULL,
                year INT NOT NULL,
                month INT NOT NULL,
                total_tokens BIGINT DEFAULT 0,
                total_cost_usd NUMERIC(12, 4) DEFAULT 0,
                request_count INT DEFAULT 0,
                avg_daily_tokens BIGINT DEFAULT 0,
                free_tier_pct NUMERIC(5, 2) DEFAULT 0,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                UNIQUE(agent_id, year, month)
            )
        """)
        
        # Indexes
        cur.execute("CREATE INDEX IF NOT EXISTS idx_token_daily_agent_date ON token_usage_daily(agent_id, date)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_token_monthly_agent_ym ON token_usage_monthly(agent_id, year, month)")
        
        conn.commit()

def record_usage(conn, agent_id: str, tier: str, model: str, provider: str,
                 prompt_tokens: int, completion_tokens: int, cost_usd: float = 0):
    """Record a single request's token usage (upsert daily)."""
    today = datetime.now().date()
    total = prompt_tokens + completion_tokens
    
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO token_usage_daily 
            (agent_id, tier, model, provider, date, prompt_tokens, completion_tokens, total_tokens, request_count, cost_usd)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 1, %s)
            ON CONFLICT (agent_id, model, provider, date) DO UPDATE SET
                prompt_tokens = token_usage_daily.prompt_tokens + EXCLUDED.prompt_tokens,
                completion_tokens = token_usage_daily.completion_tokens + EXCLUDED.completion_tokens,
                total_tokens = token_usage_daily.total_tokens + EXCLUDED.total_tokens,
                request_count = token_usage_daily.request_count + 1,
                cost_usd = token_usage_daily.cost_usd + EXCLUDED.cost_usd
        """, (agent_id, tier, model, provider, today, prompt_tokens, completion_tokens, total, cost_usd))
        conn.commit()

def generate_monthly_report(conn, year: int, month: int, output_dir: str = "reports"):
    """Generate cost allocation report for a month."""
    os.makedirs(output_dir, exist_ok=True)
    
    start = datetime(year, month, 1)
    if month == 12:
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month + 1, 1)
    
    with conn.cursor() as cur:
        # Daily breakdown per agent
        cur.execute("""
            SELECT 
                agent_id,
                tier,
                date,
                SUM(total_tokens) as daily_tokens,
                SUM(cost_usd) as daily_cost,
                SUM(request_count) as daily_requests
            FROM token_usage_daily
            WHERE date >= %s AND date < %s
            GROUP BY agent_id, tier, date
            ORDER BY agent_id, date
        """, (start.date(), end.date()))
        daily_rows = cur.fetchall()
        
        # Monthly rollup per agent
        cur.execute("""
            SELECT 
                agent_id,
                tier,
                SUM(total_tokens) as total_tokens,
                SUM(cost_usd) as total_cost,
                SUM(request_count) as total_requests,
                COUNT(DISTINCT date) as active_days,
                SUM(CASE WHEN tier = 'tier_b' THEN total_tokens ELSE 0 END) as free_tokens,
                SUM(total_tokens) as all_tokens
            FROM token_usage_daily
            WHERE date >= %s AND date < %s
            GROUP BY agent_id, tier
            ORDER BY agent_id
        """, (start.date(), end.date()))
        monthly_rows = cur.fetchall()
        
        # Print report
        print(f"\n{'='*90}")
        print(f"TOKEN USAGE & COST ALLOCATION REPORT — {year}-{month:02d}")
        print(f"{'='*90}")
        print(f"Period: {start.strftime('%Y-%m-%d')} to {(end - timedelta(days=1)).strftime('%Y-%m-%d')}")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*90}")
        
        if not monthly_rows:
            print("\nNo usage data for this period.")
            return
        
        # Summary table
        print(f"\n{'Agent':<22} {'Tier':<8} {'Tokens':>15} {'Cost ($)':>12} {'Requests':>10} {'Days':>5} {'Free%':>8}")
        print("-" * 90)
        
        grand_tokens = 0
        grand_cost = Decimal('0')
        grand_requests = 0
        
        for row in monthly_rows:
            agent = row['agent_id']
            tier = row['tier']
            tokens = row['total_tokens'] or 0
            cost = row['total_cost'] or Decimal('0')
            requests = row['total_requests'] or 0
            days = row['active_days'] or 0
            free = row['free_tokens'] or 0
            all_t = row['all_tokens'] or 0
            free_pct = (free / all_t * 100) if all_t > 0 else 0
            
            status = "✅" if free_pct >= 90 else "⚠️" if free_pct >= 70 else "🔴"
            
            print(f"{agent:<22} {tier:<8} {tokens:>15,} {cost:>12.4f} {requests:>10,} {days:>5} {free_pct:>7.1f}% {status}")
            
            grand_tokens += tokens
            grand_cost += cost
            grand_requests += requests
        
        print("-" * 90)
        print(f"{'TOTAL':<22} {'':<8} {grand_tokens:>15,} {grand_cost:>12.4f} {grand_requests:>10,}")
        
        # Free tier target analysis
        print(f"\n📊 FREE TIER TARGET ANALYSIS (90% goal)")
        print("-" * 50)
        
        for row in monthly_rows:
            agent = row['agent_id']
            tier = row['tier']
            tokens = row['total_tokens'] or 0
            free = row['free_tokens'] or 0
            all_t = row['all_tokens'] or 0
            free_pct = (free / all_t * 100) if all_t > 0 else 0
            
            if free_pct >= 90:
                status = "✅ ON TARGET"
            elif free_pct >= 70:
                status = "⚠️  BELOW TARGET"
            else:
                status = "🔴 CRITICAL"
            
            print(f"  {agent} ({tier}): {free_pct:.1f}% free — {status}")
        
        # Upsert monthly rollup
        for row in monthly_rows:
            agent = row['agent_id']
            tier = row['tier']
            tokens = row['total_tokens'] or 0
            cost = row['total_cost'] or Decimal('0')
            requests = row['total_requests'] or 0
            days = row['active_days'] or 0
            free = row['free_tokens'] or 0
            all_t = row['all_tokens'] or 0
            free_pct = (free / all_t * 100) if all_t > 0 else 0
            avg_daily = tokens // days if days > 0 else 0
            
            cur.execute("""
                INSERT INTO token_usage_monthly 
                (agent_id, tier, year, month, total_tokens, total_cost_usd, request_count, avg_daily_tokens, free_tier_pct)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (agent_id, year, month) DO UPDATE SET
                    tier = EXCLUDED.tier,
                    total_tokens = EXCLUDED.total_tokens,
                    total_cost_usd = EXCLUDED.total_cost_usd,
                    request_count = EXCLUDED.request_count,
                    avg_daily_tokens = EXCLUDED.avg_daily_tokens,
                    free_tier_pct = EXCLUDED.free_tier_pct
            """, (agent, tier, year, month, tokens, cost, requests, avg_daily, free_pct))
        
        conn.commit()
        
        # Save JSON report
        report_data = {
            "period": f"{year}-{month:02d}",
            "generated_at": datetime.now().isoformat(),
            "agents": [
                {
                    "agent_id": r['agent_id'],
                    "tier": r['tier'],
                    "total_tokens": r['total_tokens'],
                    "total_cost_usd": float(r['total_cost']),
                    "total_requests": r['total_requests'],
                    "active_days": r['active_days'],
                    "free_tier_pct": (r['free_tokens'] / r['all_tokens'] * 100) if r['all_tokens'] > 0 else 0,
                    "on_target": (r['free_tokens'] / r['all_tokens'] * 100) >= 90 if r['all_tokens'] > 0 else True
                }
                for r in monthly_rows
            ],
            "totals": {
                "tokens": grand_tokens,
                "cost_usd": float(grand_cost),
                "requests": grand_requests
            }
        }
        
        report_path = Path(output_dir) / f"token_report_{year}_{month:02d}.json"
        with open(report_path, "w") as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n📝 Report saved to {report_path}")
        return report_data

def generate_daily_alerts(conn):
    """Check daily usage against thresholds, return alerts."""
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    
    with conn.cursor() as cur:
        cur.execute("""
            SELECT agent_id, tier, SUM(total_tokens) as tokens, SUM(cost_usd) as cost
            FROM token_usage_daily
            WHERE date = %s
            GROUP BY agent_id, tier
        """, (yesterday,))
        
        alerts = []
        for row in cur.fetchall():
            agent = row['agent_id']
            tier = row['tier']
            tokens = row['tokens']
            cost = row['cost']
            
            # Thresholds
            if tier == 'tier_a':
                if tokens > 400000:
                    alerts.append(f"⚠️  {agent} (Tier A): {tokens:,} tokens yesterday (cap 400k)")
            else:
                if tokens > 80000:
                    alerts.append(f"⚠️  {agent} (Tier B): {tokens:,} tokens yesterday (cap 80k)")
            
            # Check 7-day trend
            cur.execute("""
                SELECT SUM(total_tokens) as week_tokens
                FROM token_usage_daily
                WHERE agent_id = %s AND date >= %s AND date < %s
            """, (agent, yesterday - timedelta(days=6), today + timedelta(days=1)))
            week = cur.fetchone()
            if week and week['week_tokens']:
                daily_avg = week['week_tokens'] / 7
                if tier == 'tier_a' and daily_avg > 350000:
                    alerts.append(f"📈 {agent} (Tier A): 7-day avg {daily_avg:,.0f} tokens/day")
                elif tier == 'tier_b' and daily_avg > 70000:
                    alerts.append(f"📈 {agent} (Tier B): 7-day avg {daily_avg:,.0f} tokens/day")
        
        return alerts

def main():
    parser = argparse.ArgumentParser(description="Token accounting report generator")
    parser.add_argument("--year", type=int, default=datetime.now().year)
    parser.add_argument("--month", type=int, default=datetime.now().month)
    parser.add_argument("--output", default="reports", help="Output directory")
    parser.add_argument("--alerts-only", action="store_true", help="Only show daily alerts")
    args = parser.parse_args()
    
    conn = get_connection()
    try:
        ensure_tables(conn)
        
        if args.alerts_only:
            alerts = generate_daily_alerts(conn)
            if alerts:
                print("🚨 DAILY ALERTS:")
                for a in alerts:
                    print(f"  {a}")
            else:
                print("✅ No alerts")
        else:
            generate_monthly_report(conn, args.year, args.month, args.output)
    finally:
        conn.close()

if __name__ == "__main__":
    main()