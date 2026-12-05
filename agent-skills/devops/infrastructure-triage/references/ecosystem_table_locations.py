#!/usr/bin/env python3
"""Quick reference of where key ecosystem tables actually live.

Most "obvious" guesses are wrong. Run this at the start of any analysis
cron to avoid wasted queries against the wrong database.

Usage: python3 ecosystem_table_locations.py
"""
import psycopg2
from psycopg2 import sql

DB_HOST = "127.0.0.1"
DB_USER = "successbrian"
TARGETS = {
    "leads_db": [
        # public
        "test_emails", "test_people",
    ],
    "ecosystem_central": [
        # public
        "successbrian_outbox",     # ← MOST CONFUSING — outbox lives HERE, not leads_db
        "pipeline_throughput",     # MSV throughput snapshots
        "brian_decisions",
        "agent_messages",
        "action_items",
        "approval_queue",
        "agent_questions_queue",
        # altair schema
        "a2a_agents", "a2a_messages", "a2a_subscriptions", "a2a_topics",
        "agent_daily_status",
        "board_lifecycle", "build_bom", "component_wattage",
        "gpu_power_reqs", "gpu_specs", "inv_builds", "motherboard_specs",
        "model_registry", "msv_spotchecks", "node_types",
        "os_agent_status", "os_routing_rules", "os_task_hashes",
        "price_history_archive", "psu_specs", "purchase_phases",
        "purchase_plans", "ram_needs", "ram_profiles",
        "sale_intelligence", "sbos_huddle_prep", "sbos_training",
    ],
    "people_unified": [
        # public
        "campaign", "content_ideas", "dailyeval", "ga_lien_state",
        "georgia_lien_state", "intel_sources", "knowledge_bridge",
        "lead", "lien_processing_state", "oliabo_content",
        "oliabo_edina_leads", "oliabo_events", "oliabo_finances",
        "oliabo_leads", "oliabo_social", "pipeline_counters",
        "pipeline_health", "pipelinestatus", "reconcile_msv_ids",
        "scout", "scrape_logs", "searxng_corrections", "searxng_raw",
        "searxng_search_queue", "searxng_training_samples",
        # people schema
        "tasks",                    # ← tasks table for msv_lookup / holehe_enrich
        "people", "emails", "phones",
        "tasks_junk_purge_20260827",
        "org_tasks", "qwen_task_log",
        # altair
        "agent_dreams",
    ],
}

def main():
    issues = []
    for db, tables in TARGETS.items():
        try:
            conn = psycopg2.connect(f"dbname={db} host={DB_HOST} user={DB_USER}")
            cur = conn.cursor()
            for t in tables:
                # Try both public and <schema>.<table> for non-public
                if "." in t:
                    schema, name = t.split(".", 1)
                    q = sql.SQL("SELECT 1 FROM information_schema.tables WHERE table_schema=%s AND table_name=%s")
                    cur.execute(q, (schema, name))
                else:
                    q = sql.SQL("SELECT 1 FROM information_schema.tables WHERE table_schema='public' AND table_name=%s")
                    cur.execute(q, (t,))
                if cur.fetchone() is None:
                    issues.append((db, t))
            cur.close()
            conn.close()
        except Exception as e:
            issues.append((db, f"CONNECTION FAILED: {e}"))

    if not issues:
        print("✓ All known tables found in expected databases.")
        return 0
    print("⚠ Missing tables (verify before querying):")
    for db, t in issues:
        print(f"  {db}.{t}")
    return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
