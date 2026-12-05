#!/usr/bin/env python3
"""
Standalone freshness scorer for AnythingLLM workspaces.
Can be imported or run directly.
"""

import sqlite3
from datetime import datetime, timezone
from typing import List, Dict, Any

DB_PATH = "/home/successbrian/anything-llm/server/storage/anythingllm.db"


def score_freshness(max_created: Any, doc_count: int) -> float:
    """Compute freshness score 0.0-1.0 for a workspace."""
    if doc_count == 0 or max_created is None:
        return 0.0

    # Parse timestamp (handles ISO strings, epoch ms, epoch seconds)
    try:
        if isinstance(max_created, (int, float)):
            ts = int(max_created)
            if ts > 1e12:  # milliseconds
                dt = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
            else:  # seconds
                dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        elif isinstance(max_created, str):
            if max_created.isdigit():
                ts = int(max_created)
                if ts > 1e12:
                    dt = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
                else:
                    dt = datetime.fromtimestamp(ts, tz=timezone.utc)
            else:
                dt = datetime.fromisoformat(max_created.replace("Z", "+00:00"))
        else:
            return 0.0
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


def get_all_workspace_scores() -> List[Dict[str, Any]]:
    """Return freshness scores for all workspaces."""
    conn = sqlite3.connect(DB_PATH)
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

    results = []
    for row in cursor.fetchall():
        ws_id, name, slug, doc_count, max_created = row
        score = score_freshness(max_created, doc_count)
        results.append({
            "workspace_id": ws_id,
            "name": name,
            "slug": slug,
            "doc_count": doc_count,
            "max_created_at": max_created,
            "freshness_score": score,
            "health": "healthy" if score >= 0.5 else "stale" if score > 0 else "empty"
        })

    conn.close()
    return results


def get_overall_health() -> Dict[str, Any]:
    """Aggregate health summary."""
    scores = get_all_workspace_scores()
    healthy = sum(1 for s in scores if s["freshness_score"] >= 0.5)
    stale = sum(1 for s in scores if 0 < s["freshness_score"] < 0.5)
    empty = sum(1 for s in scores if s["freshness_score"] == 0)

    return {
        "total_workspaces": len(scores),
        "healthy": healthy,
        "stale": stale,
        "empty": empty,
        "overall_score": round(sum(s["freshness_score"] for s in scores) / len(scores), 2) if scores else 0.0,
        "workspaces": scores
    }


if __name__ == "__main__":
    import json
    health = get_overall_health()
    print(json.dumps(health, indent=2))