#!/usr/bin/env python3
"""
chat_work_launch.py — One-command background launch for Altair chat work.

WHY (Brian, 2026-10-29): Altair chat must never sit and mull over routing.
The routing decision lives HERE, in code, not in the model's head:

  - The plan is queued to successbrian_os.qwen_task_queue, drained by
    qwen-task-worker (Sonic) in the background.

Altair's whole job is: write the plan (max 7 steps, one line each),
call this once, and report the JSON result to Brian in chat.
(The DeepSeek V4 Pro handoff path was removed 2026-12-05 on Brian's
ruling -- Sonic is the only lane. A "DEEP:" step prefix is still
accepted for compatibility and stripped; the step runs on Sonic as
part of the plan like any other.)

Usage:
  chat_work_launch.py --summary "one line" --plan "step 1
  step 2
  DEEP: step needing deep reasoning" [--kind KIND] [--dry-run]

Output: one human line, then one JSON line (the launch receipt), then a
LAUNCHER_OK line (used by the project QA check).
"""

import argparse
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbos_common  # noqa: E402


def split_plan(plan_text):
    steps, deep = [], []
    for raw in (plan_text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.upper().startswith("DEEP:"):
            deep.append(line[5:].strip())
            steps.append(line[5:].strip())
        else:
            steps.append(line)
    return steps, deep


def main():
    ap = argparse.ArgumentParser(description="Launch chat work to the background")
    ap.add_argument("--summary", required=True, help="one-line summary of the work")
    ap.add_argument("--plan", required=True, help="plan steps, one per line; prefix deep steps with DEEP:")
    ap.add_argument("--kind", default="general")
    ap.add_argument("--requested-by", default="altair-chat")
    ap.add_argument("--dry-run", action="store_true", help="decide only; enqueue nothing")
    args = ap.parse_args()

    steps, deep = split_plan(args.plan)
    if not steps:
        print("error: --plan has no steps", file=sys.stderr)
        return 2
    plan_text = "\n".join("- " + s for s in steps)

    if args.dry_run:
        print(json.dumps({
            "dry_run": True, "target": "sonic",
            "deep_steps": len(deep),
        }))
        print("LAUNCHER_OK")
        return 0

    desc = ("Plan from Altair chat.\n"
            "Execute in the background and record the result.\n\n%s"
            % plan_text)
    tid = sbos_common.add_queue_task(
        args.summary, desc, source="altair-chat", priority=3)
    print("launched to Sonic background queue: task %s" % tid)
    print(json.dumps({"launched": "sonic", "id": str(tid),
                      "deep_handoff_id": None,
                      "summary": args.summary, "steps": len(steps)}))
    print("LAUNCHER_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
