#!/usr/bin/env python3
"""Dedup verification for production tracker hourly passes.

Checks whether newly fired alerts are NEW or REPEATS of existing
unacknowledged production_alerts rows for the same (pipeline, metric).

Use this in cron sessions to determine the correct response:
- If fired alerts have matching unacknowledged rows → [SILENT]
- If any fired alert lacks a matching row → proceed with escalation workflow

Usage:
    python3 scripts/verify-dedup.py

Output:
    Lists each fired alert, whether it's a REPEAT or NEW, and the
    final response: [SILENT] or list of new alerts requiring action.
"""
import os
import sys

import psycopg2

ECOSYSTEM_HOST = os.environ.get("ECOSYSTEM_HOST", "127.0.0.1")
ECOSYSTEM_USER = os.environ.get("ECOSYSTEM_USER", "postgres")
ECOSYSTEM_PASS = os.environ.get("ECOSYSTEM_PASS", "sombalance")

# Metrics to check — pulled from production_tracker.py's known alert set
FIRED_METRICS = [
    ("oliabo_leads", "leads_produced_hour"),
    ("oliabo_leads", "leads_with_email_hour"),
    ("msv_pipeline", "msv_enrich_throughput"),
    ("revenue", "revenue_hour"),
    ("vera_enricher", "vera_throughput"),
    ("email_engagement", "email_engagement_hour"),
    ("email_engagement", "emails_sent_hour"),
]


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

        print("=== PRODUCTION ALERT DEDUP VERIFICATION ===")
        print()

        new_alerts = []
        repeat_alerts = []

        for pipeline, metric in FIRED_METRICS:
            ch.execute(
                """SELECT id, pipeline_name, metric_name, current_value,
                          threshold_value, severity, acknowledged, resolved,
                          triggered_at
                   FROM production_alerts
                   WHERE pipeline_name = %s AND metric_name = %s
                     AND acknowledged = false AND resolved = false
                   ORDER BY triggered_at DESC LIMIT 1""",
                (pipeline, metric),
            )
            row = ch.fetchone()
            if row:
                repeat_alerts.append(row)
                print(f"REPEAT  {pipeline}.{metric:<30s} value={row[1]:>7} "
                      f"threshold={row[2]:>7} sev={row[5]:<8} "
                      f"id={row[0]} at {row[8]}")
            else:
                ch.execute(
                    """SELECT id, pipeline_name, metric_name, current_value,
                              threshold_value, severity, triggered_at
                       FROM production_alerts
                       WHERE pipeline_name = %s AND metric_name = %s
                         AND acknowledged = true AND resolved = false
                       ORDER BY triggered_at DESC LIMIT 1""",
                    (pipeline, metric),
                )
                ack_row = ch.fetchone()
                if ack_row:
                    print(f"ACK-OPEN {pipeline}.{metric:<30s} value={ack_row[1]:>7} "
                          f"threshold={ack_row[2]:>7} sev={ack_row[5]:<8} "
                          f"id={ack_row[0]} at {ack_row[6]} (acknowledged, unresolved)")
                else:
                    new_alerts.append((pipeline, metric))
                    print(f"NEW     {pipeline}.{metric:<30s} — NO EXISTING ROW (requires escalation)")

        print()
        print("=== SUMMARY ===")
        print(f"Repeat alerts: {len(repeat_alerts)}")
        if new_alerts:
            print(f"NEW alerts requiring action: {len(new_alerts)}")
            for p, m in new_alerts:
                print(f"  - {p}.{m}")
        else:
            print("[SILENT] — all fired alerts have existing unacknowledged rows")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
