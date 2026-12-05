#!/usr/bin/env python3
"""
A2A hub cycle report fallback — writes to agent_reports when hub is blocked.
Copy this template and customize the report data for each city.
"""
import subprocess, os, json

def write_report(agent_name, report_type, summary, details_dict):
    """Write a cycle report to agent_reports table (A2A hub fallback)."""
    env = os.environ.copy()
    env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
    
    safe_summary = summary.replace("'", "''")
    safe_details = json.dumps(details_dict).replace("'", "''")
    
    sql = (f"INSERT INTO lead_scraper.agent_reports "
           f"(agent_name, report_type, summary, details) VALUES "
           f"('{safe_summary}', '{report_type}', '{safe_summary}', '{safe_details}'::jsonb);")
    
    r = subprocess.run(
        ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
         "-d", "ecosystem_central", "-c", sql],
        capture_output=True, text=True, timeout=10, env=env)
    
    if r.returncode == 0:
        print(f"Report written to agent_reports ({report_type}).")
    else:
        print(f"Error writing report: {r.stderr[:200]}")
    return r.returncode == 0

def write_heartbeat(agent_id, status="active", extra=None):
    """Fallback heartbeat — writes agent status to agent_reports."""
    d = {"agent_id": agent_id, "status": status}
    if extra:
        d.update(extra)
    return write_report(agent_id, "heartbeat", f"Agent {agent_id} heartbeat: {status}", d)

# Example usage:
"""
write_report("oliabo-chicago", "search_cycle",
    "Chicago cycle Jul 12: found 5,124 new prospects via NPI + church.",
    {"cycle": "2026-07-12", "pipeline": "oliabo_chicago", "new_count": 5124})
"""
