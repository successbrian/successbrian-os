#!/usr/bin/env python3
"""article_pipeline_probe.py — proof piece for Brian's self-running article
pipeline (2026-12-15 01:02 CST, design SB 110792). Read-only: measures
planner intake by stage and verifies pipeline registration (Atlas node,
PM project, 9 gate steps). No publishing, no model call.
n8n note: judged per step on merit (Brian correction); writing harnesses draft.
"""
import json, subprocess, sys

def rows(sql):
    out = subprocess.run(["psql", "-d", "ecosystem_central", "-At", "-F", "\t", "-c", sql],
                         capture_output=True, text=True)
    if out.returncode:
        print(out.stderr, file=sys.stderr); sys.exit(2)
    return [l.split("\t") for l in out.stdout.strip().splitlines() if l]

def main():
    stages = {s: int(n) for s, n in rows(
        "select stage,count(*) from campaignsdesk.article_ideas group by stage")}
    node = rows("select status from atlas.nodes where node_key='proj:self-running-article-pipeline'")
    proj = rows("select status from successbrian_os.pm_projects where project_key='self-running-article-pipeline'")
    steps = rows("select step_key,status from successbrian_os.pm_steps "
                 "where source='self-running-article-pipeline' order by id")
    result = {
        "article_ideas_total": sum(stages.values()),
        "article_ideas_by_stage": stages,
        "atlas_node": node[0][0] if node else None,
        "pm_project": proj[0][0] if proj else None,
        "gate_steps": [{"key": k, "status": s} for k, s in steps],
    }
    print(json.dumps(result, indent=1))
    ok = bool(node) and bool(proj) and len(steps) == 9
    print("ARTICLE_PIPELINE_OK" if ok else "ARTICLE_PIPELINE_MISSING")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
