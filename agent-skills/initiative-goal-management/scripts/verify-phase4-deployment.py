#!/usr/bin/env python3
"""Phase 4 SBOS Deployment Verification — Ad-hoc verification script.
Run after Phase 4 deployment to confirm all 6 initiatives, 41 goals, 80 tasks, 6 graph nodes, 8 edges.
"""

import os
import subprocess
import sys

def run_sql(sql):
    cmd = f"PGPASSWORD='{os.environ.get('PGPASSWORD', '')}' psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c \"{sql}\""
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

def check(condition, name, detail=""):
    status = "OK" if condition else "FAIL"
    print(f"{status} {name}" + (f" - {detail}" if detail else ""))
    return condition

def main():
    checks = []
    
    # 1. 6 Initiatives (23-28)
    r = run_sql("SELECT id, name, type, stream_name, priority, lead_agent, progress_pct FROM public.initiatives WHERE id BETWEEN 23 AND 28 ORDER BY id;")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        count = len(lines)
        checks.append(check(count == 6, "Initiatives 23-28 exist", f"Found {count}/6"))
    else:
        checks.append(check(False, "Initiatives 23-28 exist", r.stderr[:100]))
    
    # 2. 41 Goals (1638-1678)
    r = run_sql("SELECT id, initiative_id, title, priority, created_by, progress_pct FROM public.goals WHERE id BETWEEN 1638 AND 1678 ORDER BY id;")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        count = len(lines)
        checks.append(check(count == 41, "Goals 1638-1678 exist", f"Found {count}/41"))
    else:
        checks.append(check(False, "Goals 1638-1678 exist", r.stderr[:100]))
    
    # 3. Goals distributed across 6 initiatives
    r = run_sql("SELECT initiative_id, COUNT(*) FROM public.goals WHERE id BETWEEN 1638 AND 1678 GROUP BY initiative_id ORDER BY initiative_id;")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        expected = {23: 9, 24: 10, 25: 5, 26: 5, 27: 6, 28: 6}
        ok = True
        for line in lines:
            parts = line.split('|')
            if len(parts) >= 2:
                iid = int(parts[0].strip())
                cnt = int(parts[1].strip())
                if expected.get(iid) != cnt:
                    ok = False
        checks.append(check(ok and len(lines) == 6, "Goals distributed correctly", f"Found {len(lines)} initiatives"))
    else:
        checks.append(check(False, "Goals distributed correctly", r.stderr[:100]))
    
    # 4. 80 Tasks
    r = run_sql("SELECT COUNT(*) FROM sbostasks WHERE source_entity_type IN ('task', 'n8n-goal', 'auto') AND goal_id BETWEEN 1638 AND 1678;")
    if r.returncode == 0:
        total = r.stdout.strip().split('\n')[2].strip() if len(r.stdout.strip().split('\n')) > 2 else '0'
        checks.append(check(total == '80', "Tasks for goals 1638-1678", f"Found {total} tasks (expected 80)"))
    else:
        checks.append(check(False, "Tasks check", r.stderr[:100]))
    
    # 5. Tasks per initiative
    r = run_sql("""
        SELECT i.name, COUNT(s.id) as task_count
        FROM public.initiatives i
        LEFT JOIN public.goals g ON g.initiative_id = i.id
        LEFT JOIN sbostasks s ON s.goal_id = g.id AND s.source_entity_type IN ('task', 'n8n-goal', 'auto')
        WHERE i.id BETWEEN 23 AND 28
        GROUP BY i.id, i.name ORDER BY i.id;
    """)
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        expected_tasks = {'Revenue Pipeline Completion': 23, 'Content Factory Deployment': 21, 'Social Media Intelligence & Distribution': 8, 'Affiliate Program Integration & Monetization': 7, 'Ecosystem Hygiene & Autonomous Operations': 9, 'Vibe Coding Enterprise - 40+ Sites': 12}
        ok = True
        for line in lines:
            parts = line.split('|')
            if len(parts) >= 2:
                name = parts[0].strip()
                cnt = int(parts[1].strip())
                if expected_tasks.get(name) != cnt:
                    ok = False
        checks.append(check(ok and len(lines) == 6, "Tasks per initiative correct", f"Found {len(lines)} initiatives"))
    else:
        checks.append(check(False, "Tasks per initiative", r.stderr[:100]))
    
    # 6. Graph nodes (6)
    r = run_sql("SELECT id, name, kind FROM public.graph_nodes WHERE name IN ('Revenue Pipeline Completion', 'Content Factory Deployment', 'Social Media Intelligence & Distribution', 'Affiliate Program Integration & Monetization', 'Ecosystem Hygiene & Autonomous Operations', 'Vibe Coding Enterprise - 40+ Sites');")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        count = len(lines)
        checks.append(check(count == 6, "Graph nodes for 6 initiatives", f"Found {count}/6"))
    else:
        checks.append(check(False, "Graph nodes check", r.stderr[:100]))
    
    # 7. Graph edges (8)
    r = run_sql("""
        SELECT ge.id, gn1.name as source, gn2.name as target, ge.edge_type, ge.weight
        FROM public.graph_edges ge
        JOIN public.graph_nodes gn1 ON gn1.id = ge.from_node_id
        JOIN public.graph_nodes gn2 ON gn2.id = ge.to_node_id
        WHERE gn1.name IN ('Revenue Pipeline Completion', 'Content Factory Deployment', 'Social Media Intelligence & Distribution', 'Affiliate Program Integration & Monetization', 'Ecosystem Hygiene & Autonomous Operations', 'Vibe Coding Enterprise - 40+ Sites');
    """)
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        count = len(lines)
        checks.append(check(count == 8, "Graph edges between initiatives", f"Found {count}/8"))
    else:
        checks.append(check(False, "Graph edges check", r.stderr[:100]))
    
    # 8. Initiative progress_pct = 0
    r = run_sql("SELECT id, name, progress_pct FROM public.initiatives WHERE id BETWEEN 23 AND 28 ORDER BY id;")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        all_zero = True
        for line in lines:
            parts = line.split('|')
            if len(parts) >= 3:
                try:
                    prog = int(parts[2].strip())
                    if prog != 0:
                        all_zero = False
                except:
                    all_zero = False
        checks.append(check(all_zero, "Initiatives progress_pct = 0 (new)", ""))
    else:
        checks.append(check(False, "Initiatives progress check", r.stderr[:100]))
    
    # 9. Task types valid
    r = run_sql("SELECT DISTINCT task_type FROM sbostasks WHERE goal_id BETWEEN 1638 AND 1678;")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        valid_types = {'goal_step', 'standalone', 'recurring', 'cron', 'n8n_workflow', 'n8n_node'}
        ok = all(l.strip() in valid_types for l in lines)
        checks.append(check(ok, "Task types all valid", f"Found types: {', '.join(l.strip() for l in lines)}"))
    else:
        checks.append(check(False, "Task types check", r.stderr[:100]))
    
    # 10. Worker types valid
    r = run_sql("SELECT DISTINCT worker_type FROM sbostasks WHERE goal_id BETWEEN 1638 AND 1678;")
    if r.returncode == 0:
        lines = [l for l in r.stdout.strip().split('\n')[2:] if l.strip() and not l.startswith('(')]
        valid_workers = {'altair', 'analyst', 'dealsdesk', 'dealsdesk-vision', 'decision-gate', 'developer', 'enrichment-orchestrator', 'fixer', 'graph-architect', 'monitor', 'n8n-builder', 'oliabo-lead', 'orchestrator', 'revenue-scanner', 'scout', 'writer'}
        ok = all(l.strip() in valid_workers for l in lines)
        checks.append(check(ok, "Worker types all valid", f"Found workers: {', '.join(l.strip() for l in lines)}"))
    else:
        checks.append(check(False, "Worker types check", r.stderr[:100]))
    
    passed = sum(checks)
    total = len(checks)
    print(f"\n=== PHASE 4 VERIFICATION: {passed}/{total} PASSED ===")
    return 0 if passed == total else 1

if __name__ == '__main__':
    sys.exit(main())