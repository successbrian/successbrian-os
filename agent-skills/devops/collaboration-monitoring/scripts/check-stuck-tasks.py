#!/usr/bin/env python3
"""Check for stuck tasks in both SearXNG pipeline paths."""
import subprocess
import json

def check_old_path():
    """Check old extraction daemon pipeline."""
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A"],
        input="SELECT status, COUNT(*) FROM searxng_raw GROUP BY status ORDER BY count DESC\nSELECT COUNT(*) FROM searxng_search_queue WHERE status='pending'\n",
        capture_output=True, text=True, timeout=10
    )
    return r.stdout

def check_new_path():
    """Check new worker pipeline (SQLAlchemy models)."""
    # Placeholder - extend when SQLAlchemy models are available
    return "New path check - connect via SQLAlchemy to pipeline.searxng_query_queue"

def check_stuck_qwen_tasks():
    """Check for Qwen tasks stuck in in_progress state >24h."""
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A"],
        input="SELECT id, task_type, created_at FROM people.tasks WHERE status='in_progress' AND completed_at IS NULL AND created_at < NOW() - INTERVAL '24 hours'\n",
        capture_output=True, text=True, timeout=10
    )
    if r.stdout.strip():
        print("STUCK QWEN TASKS FOUND:\n" + r.stdout)
    else:
        print("No stuck Qwen tasks\n")
    return r.stdout

if __name__ == "__main__":
    print("=== OLD PATH (searxng_processor_daemon) ===")
    print(check_old_path())
    print("\n=== NEW PATH (searxng_worker) ===")
    print(check_new_path())
    print("\n=== STUCK QWEN TASKS (>24h) ===")
    check_stuck_qwen_tasks()