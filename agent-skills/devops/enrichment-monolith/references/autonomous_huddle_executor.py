#!/usr/bin/env python3
"""
Autonomous Huddle Executor — Runs cross-VP huddles autonomously.
"""
import os
import json
import time
import asyncio
import logging
from datetime import datetime, timezone
import psycopg2
from psycopg2.extras import RealDictCursor
import urllib.request

# ── Config ─────────────────────────────────────────────────────────────────
PG_CONN = os.environ.get("PG_CONN", "host=/var/run/postgresql dbname=people_unified user=successbrian")
EC_CONN = os.environ.get("EC_CONN", "host=localhost dbname=ecosystem_central user=successbrian")
A2A_HUB = os.environ.get("A2A_HUB", "http://100.118.196.66:18087/")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("autonomous-huddle")

def get_pu_conn():
    return psycopg2.connect(PG_CONN, cursor_factory=RealDictCursor)

def get_ec_conn():
    return psycopg2.connect(EC_CONN, cursor_factory=RealDictCursor)

def a2a_send(sender, to, content):
    try:
        payload = json.dumps({"jsonrpc": "2.0", "method": "message/send", "params": {"sender": sender, "to": to, "content": content}, "id": int(time.time() * 1000)}).encode()
        req = urllib.request.Request(A2A_HUB, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())
    except Exception as e:
        log.warning("A2A send failed: %s", e)
        return {"error": str(e)}

def kb_insert(sender, target, subject, body, urgency="routine"):
    try:
        with psycopg2.connect(EC_CONN) as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency) VALUES (%s, %s, %s, %s, %s)", (sender, target, subject, body, urgency))
                conn.commit()
    except Exception as e:
        log.warning("KB insert failed: %s", e)

def run_huddle(session_id, left_agent, right_agent, focus, left_goal, right_goal, max_rounds=3):
    """Run a cross-VP huddle session."""
    log.info("Starting huddle: %s ↔ %s", left_agent, right_agent)
    
    # Notify both agents
    huddle_info = f"🤝 HUDDLE STARTED: {left_agent} ↔ {right_agent}\nFocus: {focus}\nYour goal: {left_goal if left_agent else right_goal}"
    a2a_send("huddle-system", left_agent, huddle_info)
    a2a_send("huddle-system", right_agent, huddle_info.replace(left_agent, right_agent).replace(right_agent, left_agent))
    
    # Run rounds
    for round_num in range(1, max_rounds + 1):
        log.info("  Round %d", round_num)
        
        # Left agent speaks
        left_prompt = f"""You are {left_agent} in a cross-VP huddle with {right_agent}.

HUDDLE CONTEXT:
- Focus: {focus}
- Your Goal: {left_goal}
- Their Goal: {right_goal}
- Round: {round_num} of {max_rounds}

SPEAK AS {left_agent}. Provide your perspective, requirements, concerns, or proposals.
Be specific and actionable."""
        
        a2a_send(f"huddle-orchestrator-{left_agent}", right_agent, f"🤝 HUDDLE ROUND {round_num} — {left_agent} speaking:\n\n{left_prompt}")
        time.sleep(3)
        
        # Right agent speaks
        right_prompt = f"""You are {right_agent} in a cross-VP huddle with {left_agent}.

HUDDLE CONTEXT:
- Focus: {focus}
- Your Goal: {right_goal}
- Their Goal: {left_goal}
- Round: {round_num} of {max_rounds}

SPEAK AS {right_agent}. Respond to {left_agent}'s input. Provide your perspective, requirements, concerns, or proposals."""
        
        a2a_send(f"huddle-orchestrator-{right_agent}", left_agent, f"🤝 HUDDLE ROUND {round_num} — {right_agent} speaking:\n\n{right_prompt}")
        time.sleep(3)
        
        # Log to huddle_messages
        with get_ec_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO public.huddle_messages (session_id, topic, round_num, agent, content) VALUES (%s, 'autonomous_deliberation', %s, %s, %s)", (session_id, round_num, left_agent, left_prompt))
                cur.execute("INSERT INTO public.huddle_messages (session_id, topic, round_num, agent, content) VALUES (%s, 'autonomous_deliberation', %s, %s, %s)", (session_id, round_num, right_agent, right_prompt))
                conn.commit()
    
    log.info("Huddle complete: %s", session_id)

def run_due_huddles():
    """Check for due huddles and execute them."""
    with get_ec_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT id, left_agent, right_agent, focus_template, left_goal_template, right_goal_template, max_rounds
                FROM public.autonomous_huddle_schedule
                WHERE enabled = true AND (next_run_at IS NULL OR next_run_at <= NOW())
            """)
            schedules = cur.fetchall()

    for sched in schedules:
        sched_id = sched["id"]
        left = sched["left_agent"]
        right = sched["right_agent"]
        focus = sched["focus_template"]
        left_goal = sched["left_goal_template"]
        right_goal = sched["right_goal_template"]
        max_rounds = int(sched["max_rounds"]) if sched["max_rounds"] else 3
        
        log.info("Running scheduled huddle: %s ↔ %s", left, right)
        
        # Start session
        with get_ec_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO public.huddle_sessions (left_agent, right_agent, focus, left_agent_goal, right_agent_goal, initiated_by, status)
                    VALUES (%s, %s, %s, %s, %s, 'autonomous', 'active')
                    RETURNING id
                """, (left, right, focus, left_goal, right_goal))
                session_id = cur.fetchone()["id"]
                conn.commit()
        
        # Run huddle
        run_huddle(session_id, left, right, focus, left_goal, right_goal, max_rounds)
        
        # Mark complete
        with get_ec_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE public.huddle_sessions SET status = 'completed', ended_at = NOW() WHERE id = %s", (session_id,))
                cur.execute("UPDATE public.autonomous_huddle_schedule SET last_run_at = NOW(), next_run_at = NOW() + INTERVAL '1 day' WHERE id = %s", (sched_id,))
                conn.commit()
        
        log.info("Huddle complete: %s", session_id)

def main():
    log.info("🤖 AUTONOMOUS HUDDLE EXECUTOR STARTING")
    
    while True:
        try:
            run_due_huddles()
        except Exception as e:
            log.exception("Huddle error: %s", e)
        
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    main()