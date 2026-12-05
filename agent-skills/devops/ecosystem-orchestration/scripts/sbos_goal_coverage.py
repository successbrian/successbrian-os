#!/usr/bin/env python3
"""SuccessBrian OS Goal Coverage Analyzer — heartbeat script.

Checks:
1. Orphan goals (active, no project) — especially CRITICAL/HIGH
2. Orphan projects (active, no tasks)
3. Priority inversion (MEDIUM goals with projects while CRITICAL goals don't)
4. Stalled tasks (past due date, not completed)

Usage:
  python3 sbos_goal_coverage.py

Returns:
  - 0 issues: prints "SBOS HEALTH: OK" and exits
  - >0 issues: prints each issue and summary counts

Runs via heartbeat (HEARTBEAT.md), NOT system crontab.
"""

import os
import sys
sys.path.insert(0, '/home/successbrian/.hermes/hermes-agent/venv/lib/python3.12/site-packages')

import psycopg2
from datetime import datetime, timezone

DB = "dbname=ecosystem_central host=localhost user=successbrian"


def query(sql):
    conn = psycopg2.connect(DB)
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    cur.close()
    conn.close()
    return [dict(zip(cols, r)) for r in rows]


def main():
    issues = []

    orphans = query("""
        SELECT g.id, g.priority, g.title, g.created_at::date AS created
        FROM public.goals g
        LEFT JOIN public.projects p ON p.goal_id = g.id
        WHERE g.status = 'active' AND p.id IS NULL
        ORDER BY 
          CASE g.priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 
                          WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END,
          g.id
    """)
    
    critical_orphans = [g for g in orphans if g['priority'] == 'critical']
    high_orphans = [g for g in orphans if g['priority'] == 'high']
    
    if critical_orphans:
        issues.append(f"CRITICAL: {len(critical_orphans)} critical goals have no project")
        for g in critical_orphans:
            issues.append(f"  [{g['id']}] {g['title']} (created {g['created']})")
    
    if high_orphans:
        issues.append(f"HIGH: {len(high_orphans)} high goals have no project")

    orphan_projects = query("""
        SELECT p.id, p.priority, p.title
        FROM public.projects p
        LEFT JOIN public.tasks t ON t.entity_type = 'project' AND t.entity_id = p.id
        WHERE p.status NOT IN ('completed', 'cancelled') AND t.id IS NULL
    """)
    if orphan_projects:
        issues.append(f"ORPHAN PROJECTS: {len(orphan_projects)} projects have no tasks")
        for p in orphan_projects:
            issues.append(f"  [{p['id']}] {p['priority']} {p['title']}")

    medium_with_projects = query("""
        SELECT g.id, g.title, count(p.id) AS project_count
        FROM public.goals g
        JOIN public.projects p ON p.goal_id = g.id
        WHERE g.priority = 'medium' AND g.status = 'active'
        GROUP BY g.id, g.title
    """)
    
    if medium_with_projects and critical_orphans:
        issues.append(f"PRIORITY INVERSION: {len(medium_with_projects)} MEDIUM goals have projects but {len(critical_orphans)} CRITICAL goals don't")

    stalled = query("""
        SELECT t.id, t.title, t.priority, t.due_date, t.assigned_to,
               t.due_date::date - CURRENT_DATE AS days_overdue
        FROM public.tasks t
        WHERE t.status NOT IN ('completed', 'cancelled')
          AND t.due_date IS NOT NULL
          AND t.due_date < NOW()
        ORDER BY t.due_date
        LIMIT 10
    """)
    if stalled:
        issues.append(f"STALLED: {len(stalled)} tasks past due date")
        for t in stalled:
            issues.append(f"  [{t['id']}] {t['priority']} {t['title'][:60]} — {t['days_overdue']}d overdue, assigned to {t['assigned_to']}")

    summary = query("""
        SELECT 
          (SELECT count(*) FROM public.goals WHERE status = 'active') AS goals,
          (SELECT count(*) FROM public.projects WHERE status NOT IN ('completed', 'cancelled')) AS projects,
          (SELECT count(*) FROM public.tasks WHERE status NOT IN ('completed', 'cancelled')) AS tasks
    """)[0]

    if not issues:
        print("SBOS HEALTH: OK — all active goals have projects, all projects have tasks, no priority inversions.")
        print(f"  {summary['goals']} goals -> {summary['projects']} projects -> {summary['tasks']} tasks")
        return

    print(f"SBOS HEALTH: {len(issues)} issues found")
    print(f"  {summary['goals']} goals -> {summary['projects']} projects -> {summary['tasks']} tasks")
    print(f"  {len(orphans)} orphan goals ({len(critical_orphans)} critical, {len(high_orphans)} high)")
    print()
    for i in issues:
        print(i)


if __name__ == "__main__":
    main()
