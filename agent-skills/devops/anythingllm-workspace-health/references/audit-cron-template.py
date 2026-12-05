#!/usr/bin/env python3
"""
Hourly AnythingLLM workspace health audit.
Run via cron: 0 * * * * /home/successbrian/.hermes/profiles/altair/skills/devops/anythingllm-workspace-health/references/audit-cron-template.py
Outputs JSON to /home/successbrian/.hermes/memories/anythingllm-freshness.json
"""

import sqlite3
import glob
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = "/home/successbrian/anything-llm/server/storage/anythingllm.db"
STORAGE_PATH = "/home/successbrian/anything-llm/storage/documents/custom-documents"
OUTPUT_PATH = "/home/successbrian/.hermes/memories/anythingllm-freshness.json"
SERVICE_NAME = "anythingllm-server.service"
API_PORT = 3001


def get_service_status():
    """Check systemd service and HTTP endpoint."""
    try:
        result = subprocess.run(
            ["systemctl", "is-active", SERVICE_NAME],
            capture_output=True, text=True, timeout=5
        )
        systemd_status = result.stdout.strip()
    except Exception:
        systemd_status = "unknown"

    try:
        result = subprocess.run(
            ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"http://localhost:{API_PORT}"],
            capture_output=True, text=True, timeout=5
        )
        http_status = result.stdout.strip()
    except Exception:
        http_status = "000"

    return {"systemd": systemd_status, "http": http_status}


def get_workspace_freshness(conn):
    """Query SQLite for per-workspace doc counts and max createdAt."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT w.id, w.name, w.slug,
               COUNT(wd.id) as doc_count,
               MAX(wd.createdAt) as max_created
        FROM workspaces w
        LEFT JOIN workspace_documents wd ON w.id = wd.workspaceId
        GROUP BY w.id, w.name, w.slug
        ORDER BY w.id
    """)
    rows = cursor.fetchall()

    workspaces = []
    for row in rows:
        ws_id, name, slug, doc_count, max_created = row
        workspaces.append({
            "id": ws_id,
            "name": name,
            "slug": slug,
            "doc_count": doc_count,
            "max_created_at": max_created,
            "freshness_score": score_freshness(max_created, doc_count)
        })
    return workspaces


def score_freshness(max_created, doc_count):
    """Compute freshness score 0.0-1.0."""
    if doc_count == 0 or max_created is None:
        return 0.0

    # Parse timestamp (handles both ISO and epoch ms)
    try:
        if isinstance(max_created, (int, float)) or (isinstance(max_created, str) and max_created.isdigit()):
            ts = int(max_created)
            if ts > 1e12:  # milliseconds
                dt = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
            else:  # seconds
                dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        else:
            dt = datetime.fromisoformat(max_created.replace("Z", "+00:00"))
    except Exception:
        return 0.0

    now = datetime.now(timezone.utc)
    days_ago = (now - dt).days

    if days_ago < 7:
        return 1.0
    elif days_ago < 30:
        return 0.5
    elif days_ago < 90:
        return 0.1
    else:
        return 0.0


def get_orphan_count(conn):
    """Count orphan files (disk vs DB)."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM workspace_documents")
    db_count = cursor.fetchone()[0]

    disk_files = glob.glob(f"{STORAGE_PATH}/*.json")
    disk_count = len(disk_files)

    return {
        "db_linked": db_count,
        "disk_files": disk_count,
        "orphans": disk_count - db_count,
        "orphan_rate_pct": round(100 * (disk_count - db_count) / disk_count, 1) if disk_count > 0 else 0
    }


def get_api_keys(conn):
    """List valid SQLite API keys."""
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, secret, createdAt FROM api_keys")
    return [
        {"id": r[0], "name": r[1], "secret_prefix": r[2][:20] + "..." if r[2] else None, "created_at": r[3]}
        for r in cursor.fetchall()
    ]


def main():
    conn = sqlite3.connect(DB_PATH)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": get_service_status(),
        "workspaces": get_workspace_freshness(conn),
        "orphans": get_orphan_count(conn),
        "api_keys": get_api_keys(conn),
        "alerts": []
    }

    # Generate alerts
    for ws in report["workspaces"]:
        if ws["freshness_score"] < 0.5:
            report["alerts"].append({
                "level": "warning" if ws["freshness_score"] > 0 else "critical",
                "message": f"Workspace '{ws['name']}' (id={ws['id']}) is stale: score={ws['freshness_score']}, last_update={ws['max_created_at']}"
            })

    if report["orphans"]["orphan_rate_pct"] > 50:
        report["alerts"].append({
            "level": "warning",
            "message": f"High orphan rate: {report['orphans']['orphan_rate_pct']}% ({report['orphans']['orphans']} orphan files)"
        })

    if report["service"]["systemd"] != "active" or report["service"]["http"] != "200":
        report["alerts"].append({
            "level": "critical",
            "message": f"Service unhealthy: systemd={report['service']['systemd']}, http={report['service']['http']}"
        })

    conn.close()

    # Write output
    Path(OUTPUT_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    # Print summary
    print(f"[{report['timestamp']}] AnythingLLM Health Audit")
    print(f"  Service: systemd={report['service']['systemd']} http={report['service']['http']}")
    print(f"  Workspaces: {len(report['workspaces'])} total")
    for ws in report["workspaces"]:
        status = "🟢" if ws["freshness_score"] >= 0.5 else "🟡" if ws["freshness_score"] > 0 else "🔴"
        print(f"    {status} {ws['name']}: {ws['doc_count']} docs, score={ws['freshness_score']}")
    print(f"  Orphans: {report['orphans']['orphans']} ({report['orphans']['orphan_rate_pct']}%)")
    if report["alerts"]:
        print(f"  ALERTS: {len(report['alerts'])}")
        for a in report["alerts"]:
            print(f"    [{a['level'].upper()}] {a['message']}")

    # Exit code: 0 = healthy, 1 = warnings, 2 = critical
    critical = any(a["level"] == "critical" for a in report["alerts"])
    warning = any(a["level"] == "warning" for a in report["alerts"])
    sys.exit(2 if critical else 1 if warning else 0)


if __name__ == "__main__":
    main()