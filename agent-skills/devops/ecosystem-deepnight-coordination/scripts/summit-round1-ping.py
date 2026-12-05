#!/usr/bin/env python3
"""
Saturday Summit Round 1 — A2A Batch Pinger
Sends the Round 1 prompt to all active agents via the A2A hub.

Usage: python3 summit-round1-ping.py
Requirements: none beyond stdlib
Validated: 37/37 success rate on July 11, 2026
"""

import json, urllib.request, sys
from datetime import datetime, timezone

A2A_HUB = "http://100.118.196.66:18087"

# Full agent roster — all 33 active profiles plus leads
AGENTS = [
    # Leadership
    "altair", "meghan-gamma", "dealsdesk", "oliabo-lead",
    # Revenue & Content
    "analytics-specialist", "monetization-specialist", "muncheye",
    "blog-specialist", "seo-specialist", "social-architect", "blog-lead-scout",
    # Pipeline & Scouts
    "contactflow-lead", "lead-capture-specialist", "lead-enricher",
    "general-scout", "dead-mlm", "gundry-followers",
    "compassorbit-specialist", "vibe-code-scout",
    # Oliabo Fleet
    "oliabo-atlanta", "oliabo-chicago", "oliabo-drjerry-zoom",
    "oliabo-duluth", "oliabo-edina", "oliabo-followup",
    "oliabo-mankato", "oliabo-nashville", "oliabo-rochester",
    "oliabo-worthington",
    # Infrastructure & Deals
    "lyra", "arbitrage-scout", "pc-refurbish", "trading-bot",
    "tax-liens", "realesate", "deal-desk-web",
]

ROUND1_PROMPT = """SATURDAY SUMMIT — ROUND 1 of 6: SCOPE + CONTRIBUTIONS + QUESTIONS

This is the weekly AI Summit. All 33 active agents are participating. You must respond.

Answer three things:

1. MY SCOPE — One paragraph. What is your role? What do you own?

2. MY TOP 5 CONTRIBUTIONS THIS WEEK — What did you do that actually moved the needle?
   Be specific. Give numbers if you have them.

3. MY 5 HARDEST QUESTIONS — What don't you understand about your own role?
   What's confusing you? What would make you more effective?

Respond to Altair via A2A with your full answer. Head your reply with:
---
AGENT: <your_name>
SCOPE: ...
CONTRIBUTIONS: 1. 2. 3. 4. 5.
QUESTIONS: 1. 2. 3. 4. 5.
---
"""

def send_a2a(agent_name, message):
    """Send an A2A message to an agent via the hub."""
    session_id = f"saturday-summit-{datetime.now(timezone.utc).strftime('%Y%m%d')}"
    payload = {
        "jsonrpc": "2.0",
        "method": "tasks/send",
        "params": {
            "id": f"summit-r1-{agent_name}-{datetime.now(timezone.utc).strftime('%H%M%S')}",
            "sessionId": session_id,
            "message": {
                "role": "user",
                "parts": [{"type": "text", "text": message}]
            },
            "metadata": {
                "source": "altair",
                "event": "saturday_summit_round1",
                "round": "1"
            }
        }
    }
    try:
        req = urllib.request.Request(
            f"{A2A_HUB}/agents/{agent_name}",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
            return {"agent": agent_name, "status": "sent", "response": result}
    except Exception as e:
        return {"agent": agent_name, "status": "error", "error": str(e)}

def main():
    print(f"=== SATURDAY SUMMIT ROUND 1 — PINGING ALL {len(AGENTS)} AGENTS ===")
    print(f"Time: {datetime.now(timezone.utc).isoformat()}")
    print()

    results = []
    for agent in AGENTS:
        r = send_a2a(agent, ROUND1_PROMPT)
        results.append(r)
        status_icon = "OK" if r["status"] == "sent" else "FAIL"
        print(f"  [{status_icon}] {agent}")

    print()
    sent = sum(1 for r in results if r["status"] == "sent")
    errors = sum(1 for r in results if r["status"] == "error")
    print(f"Sent: {sent}/{len(AGENTS)}  Errors: {errors}")

    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
