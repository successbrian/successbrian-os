#!/usr/bin/env python3
"""
MSV Performance Monitor — Standalone class for monitoring MSV pipeline health.
"""
import os
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timezone, timedelta

# ── Config ─────────────────────────────────────────────────────────────────
PG_CONN = os.environ.get("PG_CONN", "host=/var/run/postgresql dbname=people_unified user=successbrian")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] [msv-monitor] %(message)s")
log = logging.getLogger("msv-performance-monitor")


class MSVPerformanceMonitor:
    """Measures MSV pipeline performance and detects stuck states."""

    def __init__(self):
        self.metrics = {}

    def get_pu_conn(self):
        return psycopg2.connect(PG_CONN, cursor_factory=RealDictCursor)

    def collect(self):
        with self.get_pu_conn() as conn:
            with conn.cursor() as cur:
                # MSV Lookup pipeline
                cur.execute("""
                    SELECT 
                        COUNT(*) FILTER (WHERE status = 'pending') as pending,
                        COUNT(*) FILTER (WHERE status = 'completed' AND completed_at > NOW() - INTERVAL '1 hour') as completed_1h,
                        COUNT(*) FILTER (WHERE status = 'completed' AND completed_at > NOW() - INTERVAL '24 hours') as completed_24h,
                        COUNT(*) FILTER (WHERE status = 'failed') as failed,
                        AVG(EXTRACT(EPOCH FROM (completed_at - created_at))) FILTER (WHERE status = 'completed' AND completed_at > NOW() - INTERVAL '1 hour') as avg_latency_sec
                    FROM people.tasks
                    WHERE task_type = 'msv_lookup';
                """)
                self.metrics["msv_lookup"] = cur.fetchone()

                # MSV Enrich pipeline
                cur.execute("""
                    SELECT 
                        COUNT(*) FILTER (WHERE status = 'pending') as pending,
                        COUNT(*) FILTER (WHERE status = 'completed' AND completed_at > NOW() - INTERVAL '1 hour') as completed_1h,
                        COUNT(*) FILTER (WHERE status = 'failed') as failed
                    FROM people.tasks
                    WHERE task_type = 'msv_enrich';
                """)
                self.metrics["msv_enrich"] = cur.fetchone()

                # Browser worker health
                cur.execute("""
                    SELECT 
                        COUNT(*) as total,
                        COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '10 minutes') as active_10m,
                        COUNT(*) FILTER (WHERE created_at < NOW() - INTERVAL '30 minutes') as stale_30m
                    FROM people.tasks
                    WHERE task_type IN ('msv_lookup', 'msv_enrich') AND status = 'in_progress';
                """)
                self.metrics["browser_workers"] = cur.fetchone()

                # Stuck detection: tasks in progress > 30 min
                cur.execute("""
                    SELECT COUNT(*) as stuck_count,
                           MIN(created_at) as oldest_stuck
                    FROM people.tasks
                    WHERE task_type IN ('msv_lookup', 'msv_enrich')
                    AND status = 'in_progress'
                    AND created_at < NOW() - INTERVAL '30 minutes';
                """)
                self.metrics["stuck"] = cur.fetchone()

        return self.metrics

    def is_stuck(self):
        """Returns True if MSV appears stuck."""
        m = self.metrics
        stuck = m.get("stuck", {})
        browser = m.get("browser_workers", {})
        lookup = m.get("msv_lookup", {})

        conditions = []
        if stuck.get("stuck_count", 0) > 10:
            conditions.append(f"stuck_tasks={stuck['stuck_count']}")
        if browser.get("stale_30m", 0) > 5:
            conditions.append(f"stale_browsers={browser['stale_30m']}")
        if lookup.get("completed_1h", 0) == 0 and lookup.get("pending", 0) > 1000:
            conditions.append("lookup_throughput_zero")

        return len(conditions) > 0, conditions


if __name__ == "__main__":
    monitor = MSVPerformanceMonitor()
    metrics = monitor.collect()
    stuck, reasons = monitor.is_stuck()
    
    print("MSV Metrics:")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
    print(f"\nStuck: {stuck}, Reasons: {reasons}")