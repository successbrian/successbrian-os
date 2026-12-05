#!/usr/bin/env python3
"""
Saturday Summit Chase Sequence — A2A Re-Ping + Cron Job Firing
Forces non-responsive agents to wake up and process Round 1.

Run this 2 minutes after summit-round1-ping.py if agents haven't responded.

Usage: python3 summit-chase.py
Requirements: hermes CLI in PATH, psycopg2
"""
import json, os, subprocess, psycopg2, urllib.request
from datetime import datetime, timezone

A2A_HUB = "http://100.118.196.66:18087"
HERMES = os.path.expanduser("~/.local/bin/hermes")

ALL_AGENTS = [
    "altair", "meghan-gamma", "dealsdesk", "oliabo-lead",
    "analytics-specialist", "arbitrage-scout", "compassorbit-specialist",
    "contactflow-lead", "dead-mlm", "deal-desk-web",
    "general-scout", "gotbackup", "gundry-followers",
    "lead-capture-specialist", "lead-enricher", "lyra",
    "monetization-specialist", "muncheye", "pc-refurbish",
    "realesate", "tax-liens", "trading-bot", "vibe-code-scout",
    "oliabo-atlanta", "oliabo-chicago", "oliabo-drjerry-zoom",
    "oliabo-duluth", "oliabo-edina", "oliabo-followup",
    "oliabo-mankato", "oliabo-nashville", "oliabo-rochester",
    "oliabo-worthington", "blog-specialist", "seo-specialist",
    "social-architect", "blog-lead-scout",
]

# Agent -> (profile, job_id) mapping from profile-specific cron/jobs.json
AGENT_CRON_MAP = {
    "analytics-specialist": ("analytics-specialist", "analytics-daily-brief"),
    "arbitrage-scout": ("arbitrage-scout", "arbitrage-morning-scan"),
    "compassorbit-specialist": ("compassorbit-specialist", "1901000001-compassorbit-enrich"),
    "contactflow-lead": ("contactflow-lead", "2001000001-crm-pipeline-audit"),
    "dead-mlm": ("dead-mlm", "dead-mlm-search"),
    "deal-desk-web": ("deal-desk-web", "deal-desk-web-improve"),
    "general-scout": ("general-scout", "general-search-cycle"),
    "gotbackup": ("gotbackup", "d87d825102ca"),
    "gundry-followers": ("gundry-followers", "1780963323-gundry-search"),
    "lead-capture-specialist": ("lead-capture-specialist", "lead-capture-4h-sweep"),
    "lead-enricher": ("lead-enricher", "lead-enricher-search"),
    "lyra": ("lyra", "lyra-health-check"),
    "monetization-specialist": ("monetization-specialist", "monetization-4h-sweep"),
    "muncheye": ("muncheye", "muncheye-2am-scan"),
    "pc-refurbish": ("pc-refurbish", "pc-refurbish-a2a-poll"),
    "realesate": ("realesate", "realesate-hunt-cycle"),
    "tax-liens": ("tax-liens", "tax-liens-hunt-cycle"),
    "trading-bot": ("trading-bot", "trading-bot-portfolio-scan"),
    "vibe-code-scout": ("vibe-code-scout", "vibe-code-8am-daily-scan"),
    "oliabo-atlanta": ("oliabo-atlanta", "1780963323-atlanta-search"),
    "oliabo-chicago": ("oliabo-chicago", "1780963323-chicago-search"),
    "oliabo-drjerry-zoom": ("oliabo-drjerry-zoom", "drjerry-find-leads"),
    "oliabo-duluth": ("oliabo-duluth", "oliabo-duluth-search-cycle"),
    "oliabo-edina": ("oliabo-edina", "30c8fcb13430"),
    "oliabo-followup": ("oliabo-followup", "oliabo-followup-cycle"),
    "oliabo-lead": ("oliabo-lead", "d8fb2dfbb6b6"),
    "oliabo-mankato": ("oliabo-mankato", "oliabo-mankato-search-cycle"),
    "oliabo-nashville": ("oliabo-nashville", "oliabo-nashville-search-cycle"),
    "oliabo-rochester": ("oliabo-rochester", "oliabo-rochester-search-cycle"),
    "oliabo-worthington": ("oliabo-worthington", "oliabo-worthington-search-cycle"),
    "dealsdesk": ("dealsdesk", "dealsdesk-cycle"),
    "meghan-gamma": ("altair", "meghan-shift-briefing"),
}

URGENT_PROMPT = """URGENT: Saturday Summit Round 1 is running NOW. Brian is waiting for your response.

You were pinged at 8:00am. Respond IMMEDIATELY with:

1. MY SCOPE — One paragraph. What is your role?
2. MY TOP 5 CONTRIBUTIONS THIS WEEK — Specific accomplishments with numbers.
3. MY 5 HARDEST QUESTIONS — What don't you understand about your own role?

Respond via A2A to Altair. This is urgent."""


def send_a2a(agent_name, message):
    payload = {
        "jsonrpc": "2.0",
        "method": "tasks/send",
        "params": {
            "id": f"summit-chase-{agent_name}-{datetime.now(timezone.utc).strftime('%H%M%S')}",
            "sessionId": f"saturday-summit-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
            "message": {"role": "user", "parts": [{"type": "text", "text": message}]},
            "metadata": {"source": "altair", "event": "saturday_summit_chase", "round": "1"}
        }
    }
    try:
        req = urllib.request.Request(
            f"{A2A_HUB}/agents/{agent_name}",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10):
            return True
    except Exception:
        return False


def poll_responses():
    """Check intel_buffer and cron output dirs for Round 1 responses."""
    responses = []
    try:
        conn = psycopg2.connect(host="/var/run/postgresql", dbname="leads_db", user="successbrian")
        cur = conn.cursor()
        cur.execute("SELECT source_agent, target_agent, substring(content,1,300) FROM intel_buffer WHERE content ILIKE '%SCOPE%' OR content ILIKE '%CONTRIBUTION%' ORDER BY id DESC LIMIT 20")
        for row in cur.fetchall():
            responses.append({"source": row[0], "target": row[1], "content": row[2][:200]})
        conn.close()
    except Exception as e:
        responses.append({"note": f"DB poll error: {e}"})
    return responses


def main():
    print("=== SATURDAY SUMMIT CHASE SEQUENCE ===")
    print(f"Time: {datetime.now().isoformat()}")
    print()

    # Phase 1: A2A re-ping all agents
    print("Phase 1: A2A re-ping with urgency...")
    sent = sum(1 for a in ALL_AGENTS if send_a2a(a, URGENT_PROMPT))
    print(f"  Sent urgent ping to {sent}/{len(ALL_AGENTS)} agents")
    print()

    # Phase 2: Fire primary cron jobs for each agent with profile context
    print("Phase 2: Force-firing agent cron jobs...")
    fired = 0
    errors = 0
    for agent, (profile, job_id) in sorted(AGENT_CRON_MAP.items()):
        cmd = [HERMES, "cron", "run", "--profile", profile, job_id]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
            if result.returncode == 0 or "success" in result.stdout.lower():
                fired += 1
            else:
                errors += 1
        except subprocess.TimeoutExpired:
            errors += 1
        except Exception:
            errors += 1

    print(f"  Fired: {fired}, Errors: {errors}")
    print()

    # Phase 3: Initial poll for responses
    print("Phase 3: Polling for initial responses...")
    poll_results = poll_responses()
    if poll_results:
        print(f"  Found {len(poll_results)} response(s):")
        for r in poll_results[:5]:
            print(f"    {r.get('source', '?')} → {r.get('content', '?')[:100]}")
    else:
        print("  No responses yet. Wait 2-3 min and re-run poll.")
    print()
    print("Done. Next step: wait 2-3 min, then poll intel_buffer for responses.")

    return 0 if errors == 0 else 1


if __name__ == "__main__":
    exit(main())
