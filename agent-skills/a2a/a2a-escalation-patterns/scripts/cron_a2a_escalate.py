#!/usr/bin/env python3
"""
Cron-safe A2A escalation script with fallback chain.
Standalone script — run via terminal('python3 /path/to/cron_a2a_escalate.py').

Usage:
    python3 cron_a2a_escalate.py "meghan-alpha" "ALERT: message body" critical

Usage in cron:
    PGHOST=100.118.53.47 PGUSER=successbrian PGPASSWORD='<your-pgpassword>' \\
      PGDATABASE=ecosystem_central python3 /path/to/cron_a2a_escalate.py \\
      "meghan-alpha" "ALERT message" critical

Requirements: psycopg2 (pip install psycopg2-binary)

Pitfalls fixed (Sep 7, 2026):
  - agents_known from rpc.discover is a LIST, not dict — always isinstance() check
  - knowledge_bridge uses target_agent/source_agent (NOT target/source)
  - knowledge_bridge urgency must be IN ('routine','important','critical') — NOT 'normal'
  - A2A hub requires BOTH 'from' and 'agentId' in params (not just agentId)
  - A2A hub at 127.0.0.1:18087 (local) — no tirith raw_ip_url or plain_http blocks;
"""
import json, urllib.request, time, sys, os
import psycopg2

A2A_HUB = "http://127.0.0.1:18087"
AGENT_ID = "altair"


def a2a_call(method, params=None, timeout=10):
    body = {"jsonrpc": "2.0", "method": method, "id": int(time.time() * 1000)}
    if params:
        body["params"] = params
    req = urllib.request.Request(A2A_HUB, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"http_error": e.code, "body": e.read().decode()}
    except Exception as e:
        return {"error": str(e)}


def is_agent_registered(agent_name, timeout=10):
    """Check if an agent is registered on the A2A hub."""
    result = a2a_call("rpc.discover", timeout=timeout)
    if "error" in result or "http_error" in result:
        return None  # hub unreachable — try fallback
    agents = result.get("result", {}).get("agents_known", [])
    # agents_known is a LIST, not a dict — see pitfall above
    if isinstance(agents, list):
        return agent_name in agents
    elif isinstance(agents, dict):
        return agent_name in agents
    return False


def send_a2a(to, message, priority="high", msg_type="directive"):
    """Send message via A2A Hub JSON-RPC."""
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000),
        "method": "message/send",
        "params": {
            "to": to,
            "from": AGENT_ID,       # CRITICAL: hub requires 'from' field
            "agentId": AGENT_ID,     # CRITICAL: hub requires 'agentId' field (sender)
            "payload": {"message": message, "priority": priority},
            "msg_type": msg_type,
        },
    }
    req = urllib.request.Request(A2A_HUB, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}


def escalate_knowledge_bridge(to_agent, message, urgency="critical"):
    """Fallback 2: Write to knowledge_bridge table in ecosystem_central DB."""
    conn = psycopg2.connect(
        host=os.environ.get("PGHOST", "100.118.53.47"),
        user=os.environ.get("PGUSER", "successbrian"),
        password=os.environ.get("PGPASSWORD", ""),
        dbname=os.environ.get("PGDATABASE", "ecosystem_central"),
        port=int(os.environ.get("PGPORT", "5432")),
    )
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency) VALUES (%s, %s, %s, %s)",
        (AGENT_ID, to_agent, message, urgency),
    )
    conn.commit()
    cur.close()
    conn.close()
    return {"via": "knowledge_bridge", "target": to_agent, "urgency": urgency}


def escalate_monitoring_health(check_name, status, value, message, threshold=""):
    """Fallback 3: Log to monitoring_system_health table."""
    conn = psycopg2.connect(
        host=os.environ.get("PGHOST", "100.118.53.47"),
        user=os.environ.get("PGUSER", "successbrian"),
        password=os.environ.get("PGPASSWORD", ""),
        dbname=os.environ.get("PGDATABASE", "ecosystem_central"),
        port=int(os.environ.get("PGPORT", "5432")),
    )
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO monitoring_system_health
           (system_name, check_name, status, value, threshold, message, checked_at)
           VALUES (%s, %s, %s, %s, %s, %s, NOW())""",
        ("altair", check_name, status, value, threshold, message),
    )
    conn.commit()
    cur.close()
    conn.close()
    return {"via": "monitoring_system_health", "check": check_name, "status": status}


def escalate(to_agent, message, urgency="critical"):
    """Full fallback chain: A2A → knowledge_bridge → monitoring_system_health."""
    registered = is_agent_registered(to_agent)
    if registered is None:
        print(f"A2A hub unreachable. Falling back to knowledge_bridge.")
        return escalate_knowledge_bridge(to_agent, message, "routine")

    if registered:
        result = send_a2a(to_agent, message)
        resp = result.get("result", {})
        if resp.get("sent"):
            print(f"A2A sent successfully: {resp}")
            return result
        elif "error" in result:
            print(f"A2A send failed: {result['error']}")
    else:
        print(f"Agent '{to_agent}' not registered on hub. Using fallbacks.")

    # Fallback to knowledge_bridge
    print("Trying knowledge_bridge fallback...")
    kb_result = escalate_knowledge_bridge(to_agent, message,
        "important" if urgency == "critical" else urgency)
    print(f"knowledge_bridge: {kb_result}")

    # Also log to monitoring_system_health
    escalate_monitoring_health(
        check_name=f"a2a_escalation_to_{to_agent}",
        status="critical" if urgency == "critical" else "warning",
        value=f"urgency={urgency}",
        message=message[:500],
        threshold="A2A delivery",
    )

    return {"primary": "a2a_unavailable", "fallback": kb_result}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 cron_a2a_escalate.py <to_agent> <message> [urgency]")
        sys.exit(1)

    to_agent = sys.argv[1]
    message = sys.argv[2]
    urgency = sys.argv[3] if len(sys.argv) > 3 else "critical"

    result = escalate(to_agent, message, urgency)
    print(json.dumps(result, indent=2))
