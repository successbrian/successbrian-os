#!/usr/bin/env python3
"""Read-only verification of production alert state and escalation cooldowns.

Use this when you need to inspect current alert metrics and cooldown status
without mutating alert state. Unlike `production_reactions.py`, this script
does NOT acknowledge alerts or send HUP signals.

Usage:
    python3 scripts/verify_alerts.py

Output:
    === ALERT METRICS VERIFICATION ===
    <pipeline>.<metric>: current=<value>, target=<value>, triggered=<timestamp>
    ...

    === ESCALATION COOLDOWN CHECK (last 6h) ===
    escalation: <message_text>... at <timestamp>
"""
import os
import sys

import psycopg2

ECOSYSTEM_HOST = os.environ.get("ECOSYSTEM_HOST", "127.0.0.1")
ECOSYSTEM_USER = os.environ.get("ECOSYSTEM_USER", "postgres")
ECOSYSTEM_PASS = os.environ.get("ECOSYSTEM_PASS", "sombalance")


def get_conn():
    return psycopg2.connect(
        host=ECOSYSTEM_HOST,
        port=5432,
        dbname="ecosystem_central",
        user=ECOSYSTEM_USER,
        password=ECOSYSTEM_PASS,
    )


def main():
    conn = get_conn()
    try:
        ch = conn.cursor()

        print("=== ALERT METRICS VERIFICATION ===")

        alerts = [
            ("oliabo_leads", "leads_with_email_hour"),
            ("msv_pipeline", "msv_enrich_throughput"),
            ("revenue", "revenue_hour"),
            ("vera_enricher", "vera_throughput"),
            ("email_engagement", "email_engagement_hour"),
            ("email_engagement", "emails_sent_hour"),
        ]

        for pipeline, metric in alerts:
            ch.execute(
                """SELECT metric_name, current_value, threshold_value, triggered_at
                FROM production_alerts
                WHERE pipeline_name = %s AND metric_name = %s
                  AND resolved = false AND acknowledged = false
                ORDER BY triggered_at DESC LIMIT 1""",
                (pipeline, metric),
            )
            row = ch.fetchone()
            if row:
                print(
                    f"{pipeline}.{metric}: current={row[1]}, target={row[2]}, triggered={row[3]}"
                )
            else:
                print(f"{pipeline}.{metric}: NO ACTIVE ALERT")

        print()
        print("=== ESCALATION COOLDOWN CHECK (last 6h) ===")
        ch.execute(
            """SELECT agent, message_text, created_at
            FROM successbrian_outbox
            WHERE agent = 'altair'
              AND message_text LIKE '%%PRODUCTION ALERT%%'
              AND created_at > NOW() - INTERVAL '6 hours'
            ORDER BY created_at DESC"""
        )
        rows = ch.fetchall()
        for r in rows:
            print(f"escalation: {r[1][:120]}... at {r[2]}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
