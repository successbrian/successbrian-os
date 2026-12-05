#!/usr/bin/env python3
"""
Huddle Management - Daily Autonomous Cycle
Runs after Brian goes to sleep:
1. Scan for upgrade potentials
2. Generate daily agenda
3. Run all scheduled huddles
4. Post-huddle: MEMORY.md, knowledge_bridge, agent_dreams, follow-ups
5. Identify ecosystem service opportunities
6. Report results
"""
import os
import sys
import json
import subprocess
from datetime import datetime

# Add scripts to path
sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/huddle-management-system/scripts')
sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/huddle-system/scripts')

from huddle_management import (
    get_connection, get_pending_requests, get_vp_huddle_minimums,
    get_huddle_counts_this_week, determine_todays_huddle_targets,
    scan_for_upgrade_potentials, create_request, VP_AGENTS
)
from run_huddle import run_huddle, update_agent_memory, broadcast_knowledge_bridge, write_agent_dream, detect_followup_huddles

REPORT_PATH = f"/tmp/huddle_daily_cycle_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"

def log(msg):
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line)
    with open(REPORT_PATH, "a") as f:
        f.write(line + "\n")

def main():
    log("=== Huddle Management Daily Cycle ===")
    
    # Phase 1: Scan for upgrade potentials
    log("\n[Phase 1] Scanning for upgrade potentials...")
    try:
        upgrades = scan_for_upgrade_potentials()
        log(f"Found {len(upgrades)} upgrade potentials")
        for u in upgrades:
            req_id = create_request(
                source_agent=u["source_agent"],
                request_type=u["type"],
                title=u["title"],
                description=u.get("description", ""),
                priority=u.get("priority", "normal"),
                target_vps=u.get("target_vps", []),
                related_systems=u.get("related_systems", [])
            )
            log(f"  Created request {req_id}: {u['title']}")
    except Exception as e:
        log(f"Scan failed: {e}")
    
    # Phase 2: Generate agenda
    log("\n[Phase 2] Generating daily agenda...")
    try:
        targets = determine_todays_huddle_targets()
        pending_requests = get_pending_requests(since_hours=48)
        
        log(f"Today's huddle targets: {len(targets)}")
        for t in targets:
            log(f"  - {t['vp']}: {t['reason']} ({t['priority']})")
        
        if not targets:
            log("No huddles needed today - all minimums met, no pending requests")
            return
    except Exception as e:
        log(f"Agenda generation failed: {e}")
        return
    
    # Phase 3: Run huddles (max 3 local profiles per cycle; skip Gamma-node agents)
    log("\n[Phase 3] Running huddles...")
    PROFILES_DIR = os.path.expanduser("~/.hermes/profiles")
    huddles_run = 0
    for target in targets:
        if huddles_run >= 3:
            break
        vp = target["vp"]
        if not os.path.isdir(os.path.join(PROFILES_DIR, vp)):
            log(f"Skipping {vp}: no local profile (Gamma-node agent) - requires bridge routing")
            continue
        huddles_run += 1
        log(f"\n--- Huddle with {vp} ---")
        
        # Build agenda from both sides
        vp_requests = [r for r in pending_requests if vp in (r[6] or [])]
        agenda_items = []
        
        # Altair's agenda items
        for req in vp_requests[:1]:
            agenda_items.append({
                "source_agent": "altair",
                "item_type": req[2],
                "title": req[3],
                "description": req[4],
                "priority": req[5]
            })
        
        # VP's agenda items (from their recent activity/requests)
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT source_agent, request_type, title, description, priority
                FROM public.huddle_requests
                WHERE source_agent = %s
                AND created_at > NOW() - INTERVAL '7 days'
                ORDER BY created_at DESC
                LIMIT 1
            """, (vp,))
            vp_items = cur.fetchall()
            cur.close()
            conn.close()
            
            for item in vp_items:
                agenda_items.append({
                    "source_agent": item[0],
                    "item_type": item[1],
                    "title": item[2],
                    "description": item[3],
                    "priority": item[4]
                })
        except Exception as e:
            log(f"Failed to load {vp} agenda: {e}")
        
        # Fold agenda items into the huddle summary (run_huddle reads topic from goals["summary"], not an agenda_items kwarg)
        agenda_text = ""
        if agenda_items:
            agenda_lines = [
                f"- [{item['source_agent']}] ({item['priority']}) {item['title']}"
                for item in agenda_items
            ]
            agenda_text = "\n\nAgenda:\n" + "\n".join(agenda_lines)
            # Truncate agenda_text to prevent database column overflow (summary field is VARCHAR(255))
            if len(agenda_text) > 200:
                agenda_text = agenda_text[:200] + "... [truncated]"

        try:
            # NOTE: run_huddle handles ALL post-huddle learning internally
            # (MEMORY.md, knowledge_bridge, agent_dreams, follow-up detection)
            # and returns only the session_id (not a tuple).
            session_id = run_huddle(
                left_agent="altair",
                right_agent=vp,
                focus=f"Daily huddle with {vp}",
                goals={
                    "summary": (f"Daily huddle with {vp} - {target['reason']}{agenda_text}")[:250],
                    "left_agent_goal": "Coordinate, align, make decisions",
                    "right_agent_goal": "Bring updates, raise blockers, get direction"
                },
                rounds=3
            )
            log(f"Huddle completed: session_id={session_id}")
            log("Post-huddle learning (MEMORY.md, knowledge_bridge, agent_dreams, follow-ups) handled inside run_huddle")

            # Phase 5: Ecosystem service opportunities
            if len(vp_requests) >= 2:
                log(f"Ecosystem service opportunity: {len(vp_requests)} requests from multiple agents on similar topics")
                log(f"  Consider creating shared service for: {', '.join(set(r[2] for r in vp_requests))}")

        except Exception as e:
            log(f"Huddle with {vp} failed: {e}")
    
    log("\n=== Daily Cycle Complete ===")
    log(f"Report saved: {REPORT_PATH}")

if __name__ == "__main__":
    main()
