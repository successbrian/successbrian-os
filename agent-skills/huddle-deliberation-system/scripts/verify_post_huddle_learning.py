#!/usr/bin/env python3
"""
Post-Huddle Learning Verification Script
Run after a huddle completes to verify learning protocol was followed.

Usage:
    python verify_post_huddle_learning.py <session_id>
"""

import sys
import psycopg2
from datetime import datetime, timedelta

DB_CONFIG_ALTAIR = {"host": "localhost", "user": "postgres", "database": "altair"}
DB_CONFIG_ECO = {"host": "localhost", "user": "successbrian", "database": "ecosystem_central"}

def verify_memory_updated(agent_name, session_id):
    """Check if agent's MEMORY.md was updated"""
    import os
    memory_path = f"/home/successbrian/.hermes/profiles/{agent_name}/MEMORY.md"
    if not os.path.exists(memory_path):
        return False, f"MEMORY.md not found for {agent_name}"
    with open(memory_path, "r") as f:
        content = f.read()
    if str(session_id) in content and datetime.now().strftime("%Y-%m-%d") in content:
        return True, f"MEMORY.md updated for {agent_name}"
    return False, f"MEMORY.md missing session {session_id} or today's date for {agent_name}"

def verify_agent_dreams(session_id, agents):
    """Check if agent_dreams entries exist"""
    conn = psycopg2.connect(**DB_CONFIG_ALTAIR)
    cur = conn.cursor()
    cur.execute("""
        SELECT agent, COUNT(*) FROM altair.agent_dreams 
        WHERE metadata->>'source' = 'huddle' 
        AND metadata->>'session_id' = %s
        AND agent = ANY(%s)
        AND created_at > NOW() - INTERVAL '1 hour'
        GROUP BY agent
    """, (str(session_id), agents))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    found = {r[0] for r in rows}
    missing = set(agents) - found
    if missing:
        return False, f"Missing agent_dreams for: {missing}"
    return True, f"agent_dreams found for: {found}"

def verify_knowledge_bridge(session_id):
    """Check if knowledge_bridge broadcast exists"""
    conn = psycopg2.connect(**DB_CONFIG_ALTAIR)
    cur = conn.cursor()
    cur.execute("""
        SELECT COUNT(*) FROM altair.knowledge_bridge 
        WHERE message->>'type' = 'huddle_complete'
        AND message->>'session_id' = %s
        AND target = 'all'
        AND created_at > NOW() - INTERVAL '1 hour'
    """, (str(session_id),))
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    if count > 0:
        return True, "knowledge_bridge broadcast found"
    return False, "knowledge_bridge broadcast missing"

def verify_followup_triggered(session_id):
    """Check if follow-up huddles were triggered"""
    conn = psycopg2.connect(**DB_CONFIG_ECO)
    cur = conn.cursor()
    cur.execute("""
        SELECT COUNT(*) FROM public.huddle_sessions 
        WHERE summary ILIKE '%%' || (SELECT focus FROM public.huddle_sessions WHERE id = %s) || '%%'
        AND id != %s
        AND created_at > (SELECT started_at FROM public.huddle_sessions WHERE id = %s)
    """, (str(session_id), str(session_id), str(session_id)))
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    if count > 0:
        return True, f"{count} follow-up huddle(s) triggered"
    return True, "No follow-up huddles needed (or not yet triggered)"

def main():
    if len(sys.argv) < 2:
        print("Usage: python verify_post_huddle_learning.py <session_id>")
        sys.exit(1)
    
    session_id = sys.argv[1]
    
    # Get agents from session
    conn = psycopg2.connect(**DB_CONFIG_ECO)
    cur = conn.cursor()
    cur.execute("SELECT left_agent, right_agent FROM public.huddle_sessions WHERE id = %s", (session_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    
    if not row:
        print(f"Session {session_id} not found")
        sys.exit(1)
    
    left_agent, right_agent = row
    agents = [left_agent, right_agent]
    
    print(f"=== Post-Huddle Learning Verification ===")
    print(f"Session: {session_id}")
    print(f"Agents: {left_agent} ↔ {right_agent}")
    print()
    
    all_passed = True
    
    # Check 1: MEMORY.md
    for agent in agents:
        passed, msg = verify_memory_updated(agent, session_id)
        status = "✅" if passed else "❌"
        print(f"{status} {msg}")
        if not passed:
            all_passed = False
    
    # Check 2: agent_dreams
    passed, msg = verify_agent_dreams(session_id, agents)
    status = "✅" if passed else "❌"
    print(f"{status} {msg}")
    if not passed:
        all_passed = False
    
    # Check 3: knowledge_bridge
    passed, msg = verify_knowledge_bridge(session_id)
    status = "✅" if passed else "❌"
    print(f"{status} {msg}")
    if not passed:
        all_passed = False
    
    # Check 4: follow-up huddles
    passed, msg = verify_followup_triggered(session_id)
    status = "✅" if passed else "❌"
    print(f"{status} {msg}")
    if not passed:
        all_passed = False
    
    print()
    if all_passed:
        print("🎉 ALL CHECKS PASSED — Post-huddle learning protocol followed")
        sys.exit(0)
    else:
        print("⚠️  SOME CHECKS FAILED — Learning protocol incomplete")
        sys.exit(1)

if __name__ == "__main__":
    main()