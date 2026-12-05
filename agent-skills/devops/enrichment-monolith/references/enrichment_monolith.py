#!/usr/bin/env python3
"""
Enrichment Monolith — Main monolith script for unified 5-minute cycle.
"""
import os
import sys
import time
import json
import signal
import logging
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import psycopg2
from psycopg2.extras import RealDictCursor
import urllib.request

# ── Config ─────────────────────────────────────────────────────────────────
PG_CONN = os.environ.get("PG_CONN", "host=/var/run/postgresql dbname=people_unified user=successbrian")
EC_CONN = os.environ.get("EC_CONN", "host=localhost dbname=ecosystem_central user=successbrian")
A2A_HUB_URL = os.environ.get("A2A_HUB", "http://100.118.196.66:18087/")

CYCLE_INTERVAL = int(os.environ.get("CYCLE_INTERVAL", "300"))
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "500"))

LOG_DIR = Path("/home/successbrian/.openclaw/workspace/agents/altair/logs")
REPORT_DIR = Path("/home/successbrian/.openclaw/workspace/agents/altair/reports")
STATUS_FILE = Path("/home/successbrian/.openclaw/workspace/agents/altair/health_status.md")

LOG_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [enrichment-monolith] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(LOG_DIR / "enrichment_monolith.log")],
)
log = logging.getLogger("enrichment-monolith")

running = True


def handle_signal(signum, frame):
    global running
    log.info("Signal received, shutting down...")
    running = False


signal.signal(signal.SIGTERM, handle_signal)
signal.signal(signal.SIGINT, handle_signal)


def get_pu_conn():
    return psycopg2.connect(PG_CONN, cursor_factory=RealDictCursor)


def get_ec_conn():
    return psycopg2.connect(EC_CONN, cursor_factory=RealDictCursor)


def a2a_rpc(method, params):
    try:
        payload = json.dumps({
            "jsonrpc": "2.0", "method": method, "params": params,
            "id": int(time.time() * 1000)
        }).encode()
        req = urllib.request.Request(
            A2A_HUB_URL, data=payload,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())
    except Exception as e:
        log.warning("A2A RPC failed (%s): %s", method, e)
        return {"error": str(e)}


def kb_insert(sender, target, subject, body, urgency="routine"):
    try:
        with get_ec_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
                    VALUES (%s, %s, %s, %s, %s)
                """, (sender, target, subject, body, urgency))
                conn.commit()
    except Exception as e:
        log.warning("KB insert failed: %s", e)


def json_safe_dumps(obj):
    """JSON dumps with datetime serialization support."""
    def serialize(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {k: serialize(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [serialize(v) for v in obj]
        elif isinstance(obj, tuple):
            return tuple(serialize(v) for v in obj)
        return obj
    return json.dumps(serialize(obj))


# ════════════════════════════════════════════════════════════════════════════
# INTELLIGENCE MODULES
# ════════════════════════════════════════════════════════════════════════════

class MSVPerformanceMonitor:
    """Measures MSV pipeline performance and detects stuck states."""

    def __init__(self):
        self.metrics = {}

    def collect(self):
        with get_pu_conn() as conn:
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


class HoleheTaskGenerator:
    """Generates holehe_enrich tasks for all people with emails but no holehe results."""

    def __init__(self):
        self.last_cycle_tasks = 0

    def run_cycle(self):
        with get_pu_conn() as conn:
            # 1. Count missing
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(DISTINCT e.person_id) as missing
                    FROM people.emails e
                    WHERE NOT EXISTS (
                        SELECT 1 FROM people.tasks t
                        WHERE t.person_id = e.person_id AND t.task_type = 'holehe_enrich'
                        AND t.status IN ('pending', 'completed', 'in_progress')
                    )
                    AND e.email IS NOT NULL AND e.email != ''
                """)
                row = cur.fetchone()
                missing = row["missing"] if row else 0

            # 2. Retry failed
            with conn.cursor() as cur:
                # Check columns
                cur.execute("""
                    SELECT column_name FROM information_schema.columns 
                    WHERE table_schema='people' AND table_name='tasks' 
                    AND column_name IN ('retry_count','error_message','worker_id')
                """)
                cols = {row["column_name"] for row in cur.fetchall()}
                has_retry = 'retry_count' in cols
                has_error = 'error_message' in cols
                has_worker = 'worker_id' in cols

                set_parts = ["status='pending'", "assigned_to=NULL"]
                if has_retry: set_parts.append("retry_count=COALESCE(retry_count,0)+1")
                if has_worker: set_parts.append("worker_id=NULL")
                if has_error: set_parts.append("error_message=NULL")
                where = "task_type='holehe_enrich' AND status='failed'"
                if has_retry: where += " AND (retry_count IS NULL OR retry_count < 3)"
                cur.execute(f"UPDATE people.tasks SET {', '.join(set_parts)} WHERE {where}")
                retried = cur.rowcount
            conn.commit()

            # 3. Create new tasks (batch)
            created = 0
            if missing > 0:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT DISTINCT e.person_id
                        FROM people.emails e
                        WHERE NOT EXISTS (
                            SELECT 1 FROM people.tasks t
                            WHERE t.person_id=e.person_id AND t.task_type='holehe_enrich'
                            AND t.status IN ('pending','completed','in_progress')
                        ) AND e.email IS NOT NULL AND e.email!=''
                        ORDER BY e.person_id LIMIT %s
                    """, [BATCH_SIZE])
                    pids = [r["person_id"] for r in cur.fetchall()]

                if pids:
                    with conn.cursor() as cur:
                        for pid in pids:
                            cur.execute("""
                                INSERT INTO people.tasks (person_id, task_type, status, priority, source_group)
                                VALUES (%s, 'holehe_enrich', 'pending', 50, 'holehe_task_generator')
                                ON CONFLICT DO NOTHING
                            """, [pid])
                            if cur.rowcount > 0:
                                created += 1
                    conn.commit()

        self.last_cycle_tasks = created
        return {"missing": missing, "retried": retried, "created": created}


class EnrichmentPipelineHealth:
    """Overall pipeline health check."""

    def collect(self):
        with get_pu_conn() as conn:
            with conn.cursor() as cur:
                # Holehe
                cur.execute("""
                    SELECT 
                        COUNT(*) FILTER (WHERE status='pending') as pending,
                        COUNT(*) FILTER (WHERE status='completed' AND completed_at>NOW()-INTERVAL '1 hour') as done_1h,
                        COUNT(*) FILTER (WHERE status='completed' AND completed_at>NOW()-INTERVAL '24 hours') as done_24h,
                        COUNT(*) FILTER (WHERE status='failed') as failed
                    FROM people.tasks WHERE task_type='holehe_enrich';
                """)
                holehe = cur.fetchone()

                # Vera
                cur.execute("""
                    SELECT 
                        COUNT(*) FILTER (WHERE status='pending') as pending,
                        COUNT(*) FILTER (WHERE status='completed' AND completed_at>NOW()-INTERVAL '1 hour') as done_1h
                    FROM people.tasks WHERE task_type='vera_enrich';
                """)
                vera = cur.fetchone()

                # Overall throughput
                cur.execute("""
                    SELECT task_type, status, COUNT(*) as cnt
                    FROM people.tasks
                    WHERE task_type IN ('holehe_enrich','vera_enrich','maigret_enrich','tt_enrich','enrich')
                    AND created_at > NOW() - INTERVAL '24 hours'
                    GROUP BY task_type, status ORDER BY task_type, status;
                """)
                throughput = cur.fetchall()

        return {"holehe": holehe, "vera": vera, "throughput": throughput}


# ════════════════════════════════════════════════════════════════════════════
# MONOLITH ORCHESTRATOR
# ════════════════════════════════════════════════════════════════════════════

class EnrichmentMonolith:
    """Main orchestrator — runs unified 5-minute cycle."""

    def __init__(self):
        self.msv = MSVPerformanceMonitor()
        self.holehe_gen = HoleheTaskGenerator()
        self.health = EnrichmentPipelineHealth()
        self.cycle_count = 0
        self.last_alert = {}

    def run_cycle(self):
        self.cycle_count += 1
        cycle_start = datetime.now(timezone.utc)
        log.info("=" * 60)
        log.info(f"🔄 CYCLE {self.cycle_count} START — {cycle_start.strftime('%H:%M:%S')}")
        log.info("=" * 60)

        results = {}

        # 1. MSV Performance & Stuck Detection
        log.info("📊 Collecting MSV performance...")
        msv_metrics = self.msv.collect()
        results["msv"] = msv_metrics
        stuck, reasons = self.msv.is_stuck()
        if stuck:
            self.alert_msv_stuck(reasons)

        # 2. Holehe Task Generation
        log.info("📧 Running holehe task generator...")
        holehe_result = self.holehe_gen.run_cycle()
        results["holehe_generator"] = holehe_result

        # 3. Pipeline Health
        log.info("🏥 Checking pipeline health...")
        health = self.health.collect()
        results["pipeline_health"] = health

        # 4. Write to SBOS (ecosystem_central)
        self.write_sbos_snapshot(results)

        # 5. Feed autonomous huddles (if MSV issues)
        if stuck:
            self.feed_huddle_intelligence(msv_metrics, reasons)

        # 6. Update Enrichment Specialist status
        self.update_specialist_status(results)

        elapsed = (datetime.now(timezone.utc) - cycle_start).total_seconds()
        log.info(f"✅ CYCLE {self.cycle_count} COMPLETE in {elapsed:.1f}s")
        log.info(f"   Holehe created: {holehe_result.get('created', 0)}, MSV stuck: {stuck}")
        log.info("=" * 60)

        return results

    def alert_msv_stuck(self, reasons):
        alert_key = "msv_stuck"
        now = datetime.now(timezone.utc)
        if alert_key in self.last_alert and (now - self.last_alert[alert_key]) < timedelta(minutes=30):
            return
        self.last_alert[alert_key] = now

        msg = f"""🚨 MSV STUCK DETECTED (Cycle {self.cycle_count})
Reasons: {', '.join(reasons)}
Time: {datetime.now().strftime('%H:%M:%S')}

Immediate actions needed:
1. Check browser workers (msv-scraper@, msv-firefox@)
2. Check msv-scraper logs for errors
3. Consider restarting stuck browser instances
4. Review MSV task queue for poisoned tasks"""

        kb_insert("enrichment-monolith", "altair", "MSV Stuck Alert", msg, "critical")
        kb_insert("enrichment-monolith", "meghan-alpha", "MSV Stuck Alert", msg, "important")
        a2a_rpc("message/send", {"sender": "enrichment-monolith", "to": "altair", "content": msg})
        a2a_rpc("message/send", {"sender": "enrichment-monolith", "to": "meghan-alpha", "content": msg})
        log.warning("🚨 MSV STUCK: %s", reasons)

    def feed_huddle_intelligence(self, msv_metrics, reasons):
        """Feed MSV performance data to autonomous huddle system."""
        intel = {
            "source": "enrichment-monolith",
            "type": "msv_performance",
            "cycle": self.cycle_count,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "metrics": msv_metrics,
            "stuck_reasons": reasons,
            "recommendation": "Check MSV browser workers and task queue"
        }
        kb_insert("enrichment-monolith", "autonomous-huddle", "MSV Performance Intelligence", json_safe_dumps(intel), "important")

    def write_sbos_snapshot(self, results):
        with get_ec_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO enrichment.pipeline_snapshots (cycle, timestamp, data)
                    VALUES (%s, %s, %s)
                    ON CONFLICT DO NOTHING
                """, (self.cycle_count, datetime.now(timezone.utc), json_safe_dumps(results)))
                conn.commit()

    def update_specialist_status(self, results):
        with get_ec_conn() as conn:
            with conn.cursor() as cur:
                status = {
                    "last_cycle": self.cycle_count,
                    "last_update": datetime.now(timezone.utc).isoformat(),
                    "holehe_pending": results.get("pipeline_health", {}).get("holehe", {}).get("pending", 0),
                    "holehe_throughput_1h": results.get("pipeline_health", {}).get("holehe", {}).get("done_1h", 0),
                    "msv_stuck": self.msv.is_stuck()[0],
                    "msv_throughput_1h": results.get("msv", {}).get("msv_lookup", {}).get("completed_1h", 0),
                    "holehe_tasks_created_last_cycle": results.get("holehe_generator", {}).get("created", 0),
                }
                cur.execute("""
                    INSERT INTO altair.os_agent_status (ecosystem, agent_name, status, metadata, last_seen)
                    VALUES ('successbrian-os', 'enrichment-specialist', 'active', %s, NOW())
                    ON CONFLICT (ecosystem, agent_name) 
                    DO UPDATE SET status = 'active', metadata = EXCLUDED.metadata, last_seen = NOW()
                """, (json_safe_dumps(status),))
                conn.commit()

    def run(self):
        log.info("🏗️ ENRICHMENT MONOLITH STARTING — Unified 5-minute cycle")
        log.info(f"   Interval: {CYCLE_INTERVAL}s, Batch: {BATCH_SIZE}")

        while running:
            try:
                self.run_cycle()
            except Exception as e:
                log.exception("Cycle error: %s", e)
                kb_insert("enrichment-monolith", "altair", "Enrichment Monolith Cycle Error", str(e), "critical")

            if running:
                log.info(f"Sleeping {CYCLE_INTERVAL}s...")
                for _ in range(CYCLE_INTERVAL):
                    if not running:
                        break
                    time.sleep(1)

        log.info("🏗️ ENRICHMENT MONOLITH STOPPED")


if __name__ == "__main__":
    monolith = EnrichmentMonolith()
    monolith.run()