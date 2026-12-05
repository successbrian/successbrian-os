#!/usr/bin/env python3
"""
Huddle Management System v1
- Scans ecosystem for upgrade potentials multiple times/day
- Documents ideas in huddle_requests table
- Generates daily huddle agendas
- Runs huddles with both-side agendas + training needs
- Detects follow-up huddles with other VPs
- Tracks minimum weekly huddles per VP
- Identifies ecosystem service opportunities from multi-agent requests
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Optional

import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "user": "successbrian",
    "database": "ecosystem_central",
}

ALTAIR_DB_CONFIG = {
    "host": "localhost",
    "user": "successbrian",
    "database": "altair",
}

HERMES_BIN = os.environ.get("HERMES_BIN", "hermes")
PROFILES_DIR = os.path.expanduser("~/.hermes/profiles")
VP_AGENTS = [
    "meghan-alpha",
    "dealsdesk", 
    "oliabo-lead",
    "trafficstreemz",
    "vera",
    "real-estate-lead",
    "lyra",
]


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_altair_connection():
    return psycopg2.connect(**ALTAIR_DB_CONFIG)


def create_request(source_agent, request_type, title, description="", priority="normal", target_vps=None, related_systems=None):
    """Create a new huddle request, deduping identical pending requests from the last 24h."""
    conn = get_connection()
    cur = conn.cursor()
    # Dedup: skip if an identical pending request already exists in the last 24h
    cur.execute("""
        SELECT id FROM public.huddle_requests
        WHERE source_agent = %s AND request_type = %s AND title = %s AND status = 'pending'
        AND created_at > NOW() - INTERVAL '48 hours'
        ORDER BY created_at DESC
        LIMIT 1
    """, (source_agent, request_type, title))
    existing = cur.fetchone()
    if existing:
        cur.close()
        conn.close()
        return existing[0]
    cur.execute("""
        INSERT INTO public.huddle_requests 
            (source_agent, request_type, title, description, priority, target_vps, related_systems, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'pending')
        RETURNING id
    """, (
        source_agent,
        request_type,
        title,
        description,
        priority,
        target_vps or [],
        related_systems or [],
    ))
    request_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return request_id


def get_pending_requests(since_hours=24):
    """Get pending requests from the last N hours"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, source_agent, request_type, title, description, priority, target_vps, related_systems, created_at
        FROM public.huddle_requests
        WHERE status = 'pending'
        AND created_at > NOW() - INTERVAL '%s hours'
        ORDER BY 
            CASE priority 
                WHEN 'critical' THEN 1 
                WHEN 'high' THEN 2 
                WHEN 'normal' THEN 3 
                WHEN 'low' THEN 4 
            END,
            created_at DESC
    """, (since_hours,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def get_vp_huddle_minimums():
    """Get minimum huddles per VP per week"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT vp_agent, min_huddles_per_week, min_huddles_per_day, requires_ceo_presence FROM public.vp_huddle_minimums")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {row[0]: {"min_week": row[1], "min_day": row[2], "requires_ceo": row[3]} for row in rows}


def get_huddle_counts_this_week():
    """Get huddle counts per VP for current week.

    Counts COMPLETED huddles from huddle_sessions (the table run_huddle actually
    writes to). Do NOT count huddle_schedule — it is a planning table that the
    daily cycle never populates, so counting it always returns 0 and causes the
    cadence logic to perpetually re-huddle every VP every day.

    Counts a VP when they appear as EITHER left_agent OR right_agent. The old
    query GROUPed BY right_agent only, which made left-initiated huddles
    invisible — e.g. meghan-alpha (CEO) initiates as left_agent, so her 4
    completed CEO huddles/week always showed as 0 and she was false-flagged for
    minimum_cadence every single day (pitfall #13's deeper root cause).
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT agent, COUNT(*)
        FROM (
            SELECT left_agent AS agent
            FROM public.huddle_sessions
            WHERE status = 'completed'
            AND started_at >= DATE_TRUNC('week', NOW())
            UNION ALL
            SELECT right_agent AS agent
            FROM public.huddle_sessions
            WHERE status = 'completed'
            AND started_at >= DATE_TRUNC('week', NOW())
        ) AS huddles
        GROUP BY agent
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {row[0]: row[1] for row in rows}


def determine_todays_huddle_targets():
    """Determine which VPs to huddle with today based on minimums + pending requests"""
    minimums = get_vp_huddle_minimums()
    counts = get_huddle_counts_this_week()
    pending_requests = get_pending_requests(since_hours=48)
    
    targets = []
    
    # 1. Check minimum cadence
    for vp, mins in minimums.items():
        current_count = counts.get(vp, 0)
        if current_count < mins["min_week"]:
            targets.append({
                "vp": vp,
                "reason": f"minimum_cadence (need {mins['min_week']}/week, have {current_count})",
                "priority": "high" if mins["requires_ceo"] else "normal"
            })
    
    # 2. Check pending requests targeting specific VPs
    vp_request_count = {}
    for req in pending_requests:
        req_id, source, req_type, title, desc, priority, target_vps, related_systems, created_at = req
        for vp in (target_vps or []):
            vp_request_count[vp] = vp_request_count.get(vp, 0) + 1
    
    for vp, count in vp_request_count.items():
        if count >= 2 and vp not in [t["vp"] for t in targets]:
            targets.append({
                "vp": vp,
                "reason": f"pending_requests ({count} requests waiting)",
                "priority": "high"
            })
    
    # 3. Check for CEO decision needed
    ceo_requests = [r for r in pending_requests if r[2] == 'ceo_decision_needed']
    if ceo_requests and 'meghan-alpha' not in [t["vp"] for t in targets]:
        targets.append({
            "vp": "meghan-alpha",
            "reason": f"ceo_decision_needed ({len(ceo_requests)} decisions waiting)",
            "priority": "critical"
        })
    
    return sorted(targets, key=lambda x: {"critical": 0, "high": 1, "normal": 2}.get(x["priority"], 3))


def load_profile_context(profile_name):
    soul_path = os.path.join(PROFILES_DIR, profile_name, "SOUL.md")
    memory_path = os.path.join(PROFILES_DIR, profile_name, "MEMORY.md")
    context = ""
    for path in [soul_path, memory_path]:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                context += f"\n\n--- {os.path.basename(path)} ---\n" + f.read()
    return context.strip() or f"No SOUL.md or MEMORY.md found for {profile_name}."


def build_prompt(agent, context, role, round_num, topic, history, agenda_items=None):
    system_role = "left_agent" if role == "left" else "right_agent"
    prompt = (
        f"You are {agent} in a persisted VP huddle.\n"
        f"Role: {system_role}\n"
        f"Topic: {topic}\n"
        f"Round: {round_num}\n\n"
        f"## Your Context\n{context}\n\n"
        f"## Huddle History\n"
    )
    for turn in history[-6:]:
        prompt += f"- {turn['agent']}: {turn['content']}\n"
    
    if agenda_items:
        prompt += "\n## Agenda Items\n"
        for item in agenda_items[:5]:
            prompt += f"- [{item['source_agent']}] {item['item_type']}: {item['title']}\n"
    
    prompt += (
        "\nProvide a concise, decision-oriented contribution for this round. "
        "If you identify a decision, start it with DECISION:. "
        "If you identify a task, start it with TASK:."
    )
    return prompt


def run_agent_turn(agent, prompt, timeout=180):
    prompt_path = None
    try:
        if len(prompt) > 60000:
            prompt_path = f"/tmp/huddle_prompt_{agent}_{os.getpid()}.txt"
            with open(prompt_path, "w", encoding="utf-8") as f:
                f.write(prompt)
            query = f"Read the huddle prompt from {prompt_path} and respond as {agent} in this persisted VP huddle. Follow the instructions in that file exactly."
        else:
            query = prompt
        cmd = [
            HERMES_BIN,
            "--profile",
            agent,
            "chat",
            "-q",
            query,
        ]
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return result.stdout.strip() or result.stderr.strip()
    except subprocess.TimeoutExpired:
        return f"{agent}: [timeout]"
    finally:
        if prompt_path and os.path.exists(prompt_path):
            try:
                os.remove(prompt_path)
            except OSError:
                pass


def run_huddle(left_agent, right_agent, focus, goals, agenda_items=None, rounds=3):
    """Run a huddle between two agents with merged agendas"""
    left_context = load_profile_context(left_agent)
    right_context = load_profile_context(right_agent)
    topic = goals.get("summary", focus)
    
    # Combine agendas from both sides
    combined_agenda = agenda_items or []
    
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO public.huddle_sessions (left_agent, right_agent, status, summary, focus, left_agent_goal, right_agent_goal, initiated_by)
        VALUES (%s, %s, 'active', %s, %s, %s, %s, 'altair')
        RETURNING id, started_at
        """,
        (
            left_agent,
            right_agent,
            goals.get("summary", ""),
            focus,
            goals.get("left_agent_goal", ""),
            goals.get("right_agent_goal", ""),
        ),
    )
    session_id, started_at = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    
    history = []
    for round_num in range(1, rounds + 1):
        for role, agent, context in [
            ("left", left_agent, left_context),
            ("right", right_agent, right_context),
        ]:
            prompt = build_prompt(agent, context, role, round_num, topic, history, combined_agenda)
            content = run_agent_turn(agent, prompt)
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO public.huddle_messages (session_id, topic, round_num, agent, content, response_time_ms, spoken_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
                """,
                (session_id, topic, round_num, agent, content, None),
            )
            conn.commit()
            cur.close()
            conn.close()
            history.append({"agent": agent, "content": content, "round": round_num})
    
    # Mark session complete
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE public.huddle_sessions SET status='completed', ended_at=NOW(), rounds_total=%s WHERE id=%s",
        (rounds, session_id),
    )
    conn.commit()
    cur.close()
    conn.close()
    
    return session_id, history


def parse_decisions_and_tasks(content):
    decisions = []
    tasks = []
    for line in content.splitlines():
        if line.startswith("DECISION:"):
            decisions.append(line[len("DECISION:"):].strip())
        elif line.startswith("TASK:"):
            tasks.append(line[len("TASK:"):].strip())
    return decisions, tasks


def scan_for_upgrade_potentials():
    """Scan ecosystem for upgrade potentials - run several times per day"""
    upgrades = []
    
    # Check disk space
    try:
        import shutil
        stat = shutil.disk_usage("/")
        pct_used = (stat.used / stat.total) * 100
        if pct_used > 85:
            upgrades.append({
                "type": "upgrade_potential",
                "source_agent": "altair",
                "title": "Disk space critical",
                "description": f"Disk at {pct_used:.1f}% used. Need expansion or cleanup.",
                "priority": "high",
                "target_vps": ["lyra"],
                "related_systems": ["infrastructure"]
            })
    except Exception:
        pass
    
    # Check for unmanaged (non-systemd) gateway processes.
    # The intentional fleet is systemd-managed (hermes-gateway-* units) and should
    # NOT be counted as sprawl. Real sprawl = gateway processes NOT backed by a
    # systemd unit (e.g. orphaned children of `systemd --user` from a login shell
    # autostart script duplicating a profile's gateway on every login).
    try:
        ps_result = subprocess.run(["ps", "-eo", "pid,cmd"], capture_output=True, text=True)
        gw_pids = []
        for line in ps_result.stdout.splitlines():
            if "gateway run" in line and "grep" not in line and "shlex" not in line:
                parts = line.split(None, 1)
                if parts:
                    try:
                        gw_pids.append(int(parts[0]))
                    except ValueError:
                        pass

        # Collect MainPIDs of systemd hermes-gateway-* units
        managed_pids = set()
        units_result = subprocess.run(
            ["systemctl", "list-units", "--all", "--no-pager"],
            capture_output=True, text=True,
        )
        unit_names = re.findall(r"hermes-gateway(?:-[a-z0-9-]+)?\.service", units_result.stdout)
        for unit in sorted(set(unit_names)):
            mp = subprocess.run(
                ["systemctl", "show", "-p", "MainPID", "--value", unit],
                capture_output=True, text=True,
            )
            try:
                pid = int(mp.stdout.strip())
                if pid > 0:
                    managed_pids.add(pid)
            except ValueError:
                pass

        # Also collect user-level MainPIDs (systemctl --user). The user-level layer is a
        # legitimate second layer (pitfall #8: the --profile layer actually serves the
        # registered agents). Only flag processes backed by NEITHER layer as truly unmanaged.
        try:
            user_units_result = subprocess.run(
                ["systemctl", "--user", "list-units", "--all", "--no-pager"],
                capture_output=True, text=True,
            )
            user_unit_names = re.findall(r"hermes-gateway(?:-[a-z0-9-]+)?\.service", user_units_result.stdout)
            for unit in sorted(set(user_unit_names)):
                mp = subprocess.run(
                    ["systemctl", "--user", "show", "-p", "MainPID", "--value", unit],
                    capture_output=True, text=True,
                )
                try:
                    pid = int(mp.stdout.strip())
                    if pid > 0:
                        managed_pids.add(pid)
                except ValueError:
                    pass
        except Exception:
            pass

        unmanaged = [p for p in gw_pids if p not in managed_pids]
        if unmanaged:
            upgrades.append({
                "type": "upgrade_potential",
                "source_agent": "altair",
                "title": "Unmanaged gateway processes",
                "description": (
                    f"{len(unmanaged)} gateway process(es) NOT backed by any systemd unit — "
                    f"neither system-level (/etc/systemd/system/hermes-gateway-*) nor user-level "
                    f"(systemctl --user hermes-gateway-*) (PIDs: {', '.join(map(str, unmanaged))}). "
                    f"Truly orphaned (likely a login-shell autostart script). Investigate the "
                    f"parent process and consolidate under systemd — do NOT kill PIDs blindly "
                    f"(a parent script may respawn them)."
                ),
                "priority": "medium",
                "target_vps": ["lyra"],
                "related_systems": ["gateway", "infrastructure"]
            })
    except Exception:
        pass
    
    # Check A2A hub health
    try:
        result = subprocess.run(
            ["curl", "-s", "-X", "POST", "http://100.118.196.66:18087/",
             "-H", "Content-Type: application/json",
             "-d", '{"jsonrpc":"2.0","method":"agents/list","id":1}'],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0 or "error" in result.stdout.lower():
            upgrades.append({
                "type": "upgrade_potential",
                "source_agent": "altair",
                "title": "A2A hub unhealthy",
                "description": "Hub not responding properly. Need infrastructure check.",
                "priority": "high",
                "target_vps": ["lyra", "meghan-alpha"],
                "related_systems": ["a2a", "infrastructure"]
            })
    except Exception:
        pass
    
    return upgrades


def main():
    parser = argparse.ArgumentParser(description="Huddle Management System")
    sub = parser.add_subparsers(dest="command")
    
    # Scan for upgrade potentials
    p_scan = sub.add_parser("scan", help="Scan for upgrade potentials")
    p_scan.add_argument("--interval", type=int, default=4, help="Hours between scans")
    p_scan.add_argument("--iterations", type=int, default=3, help="Number of scans")
    
    # Create huddle request
    p_request = sub.add_parser("request", help="Create a huddle request")
    p_request.add_argument("source_agent")
    p_request.add_argument("request_type", choices=['upgrade_potential', 'training_need', 'cross_agent_issue', 'ecosystem_service_proposal', 'ceo_decision_needed'])
    p_request.add_argument("title")
    p_request.add_argument("--description", default="")
    p_request.add_argument("--priority", default="normal", choices=['critical', 'high', 'normal', 'low'])
    p_request.add_argument("--target-vps", nargs="+", default=[])
    p_request.add_argument("--related-systems", nargs="+", default=[])
    
    # Generate daily agenda
    p_agenda = sub.add_parser("agenda", help="Generate daily huddle agenda")
    p_agenda.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    
    # Run scheduled huddle
    p_huddle = sub.add_parser("huddle", help="Run a huddle")
    p_huddle.add_argument("left_agent", default="altair")
    p_huddle.add_argument("right_agent")
    p_huddle.add_argument("--focus", required=True)
    p_huddle.add_argument("--summary", required=True)
    p_huddle.add_argument("--rounds", type=int, default=3)
    p_huddle.add_argument("--agenda-json", help="JSON string of agenda items")
    
    # Check huddle minimums
    p_mins = sub.add_parser("minimums", help="Check huddle minimums")
    
    args = parser.parse_args()
    
    if args.command == "scan":
        print(f"Scanning for upgrade potentials (every {args.interval}h, {args.iterations} iterations)...")
        for i in range(args.iterations):
            print(f"\n--- Scan {i+1}/{args.iterations} ---")
            upgrades = scan_for_upgrade_potentials()
            print(f"Found {len(upgrades)} upgrade potentials")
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
                print(f"  Created request {req_id}: {u['title']}")
            
            if i < args.iterations - 1:
                print(f"Sleeping {args.interval}h...")
                # In production, use cron; here we just report
                break
        
        print("\nScan complete. Requests documented in huddle_requests table.")
    
    elif args.command == "request":
        req_id = create_request(
            source_agent=args.source_agent,
            request_type=args.request_type,
            title=args.title,
            description=args.description,
            priority=args.priority,
            target_vps=args.target_vps,
            related_systems=args.related_systems
        )
        print(f"Created huddle request {req_id}")
    
    elif args.command == "agenda":
        targets = determine_todays_huddle_targets()
        print(f"\n=== Daily Huddle Agenda ({args.date}) ===\n")
        
        pending_requests = get_pending_requests(since_hours=48)
        
        for target in targets:
            vp = target["vp"]
            vp_requests = [r for r in pending_requests if vp in (r[6] or [])]
            
            print(f"## Huddle with {vp}")
            print(f"Reason: {target['reason']}")
            print(f"Priority: {target['priority']}")
            
            if vp_requests:
                print(f"\nPending requests for {vp}:")
                for req in vp_requests[:3]:
                    print(f"  - [{req[2]}] {req[3]}")
            
            # Check training needs
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT training_topic, description, priority 
                FROM public.vp_training_needs 
                WHERE vp_agent = %s AND status IN ('identified', 'scheduled_in_huddle')
                ORDER BY priority, created_at
            """, (vp,))
            training = cur.fetchall()
            cur.close()
            conn.close()
            
            if training:
                print(f"\nTraining needs for {vp}:")
                for t in training[:3]:
                    print(f"  - [{t[2]}] {t[0]}: {t[1]}")
            
            print()
    
    elif args.command == "huddle":
        agenda_items = []
        if args.agenda_json:
            try:
                agenda_items = json.loads(args.agenda_json)
            except json.JSONDecodeError:
                print("Invalid agenda JSON")
                sys.exit(1)
        
        session_id, history = run_huddle(
            left_agent=args.left_agent,
            right_agent=args.right_agent,
            focus=args.focus,
            goals={"summary": args.summary},
            agenda_items=agenda_items,
            rounds=args.rounds
        )
        print(f"Huddle completed: session_id={session_id}")
        print(f"Rounds: {args.rounds}")
        print(f"Agenda items: {len(agenda_items)}")
    
    elif args.command == "minimums":
        minimums = get_vp_huddle_minimums()
        counts = get_huddle_counts_this_week()
        
        print("\n=== VP Huddle Minimums ===\n")
        for vp, mins in minimums.items():
            current = counts.get(vp, 0)
            status = "✅" if current >= mins["min_week"] else "❌"
            print(f"{status} {vp}: {current}/{mins['min_week']} this week (min: {mins['min_week']}, requires CEO: {mins['requires_ceo']})")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
