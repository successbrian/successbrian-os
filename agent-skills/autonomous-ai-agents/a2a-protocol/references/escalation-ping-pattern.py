#!/usr/bin/env python3
"""Escalation ping protocol for huddle prep.

Steps:
1. Ping both agents via A2A (Node Zero hub)
2. Poll inbox for responses
3. If no response, escalate to escalation target
4. If A2A unstable, fallback to knowledge_bridge via psql

Usage: python3 escalation_ping.py [--escalation]
"""
import json, urllib.request, time, subprocess, sys

HUBS = ["http://100.118.196.66:18087", "http://127.0.0.1:18087"]
ALTAIR_ID = "altair"
TIMEOUT = 10
TARGETS = ["dealsdesk", "meghan-alpha"]  # ping first, escalate second
ESCALATION_TARGET = "meghan-alpha"


def a2a_call(method, params=None, hub=None, timeout=TIMEOUT):
    body = {"jsonrpc": "2.0", "method": method, "id": int(time.time() * 1000)}
    if params:
        body["params"] = params
    req = urllib.request.Request(
        hub, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def find_hub():
    for hub in HUBS:
        try:
            r = a2a_call("rpc.discover", {}, hub, timeout=5)
            agents = r.get("result", {}).get("agents_known", [])
            print(f"Hub: {hub} ({len(agents)} agents)")
            return hub
        except Exception:
            continue
    return None


def psql(sql):
    result = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", "altair", "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=15
    )
    return result.stdout.strip(), result.stderr.strip()


def write_kb_escalation(target_agents):
    """Fallback: write escalation to knowledge_bridge via psql."""
    ts = time.strftime("%Y-%m-%d %H:%M:%S-05:00")
    msg = (
        f"ESCALATION via knowledge_bridge (A2A unstable): "
        f"Altair pinged {', '.join(target_agents)} for huddle. "
        f"No response. Escalating to {ESCALATION_TARGET}. "
        f"Action: confirm attendance or take huddle solo."
    )
    sql = f"""
    INSERT INTO public.knowledge_bridge (target, source, message, created_at)
    VALUES ('all', 'altair', '{msg.replace("'", "''")}', '{ts}');
    """
    out, err = psql(sql)
    if err:
        print(f"KB write FAILED: {err}")
    else:
        print(f"KB escalation written: id={out or 'OK'}")


def main():
    is_escalation = "--escalation" in sys.argv
    hub = find_hub()
    if not hub:
        print("BOTH HUBS UNREACHABLE — writing KB escalation immediately")
        write_kb_escalation(TARGETS)
        return

    targets = TARGETS if not is_escalation else [ESCALATION_TARGET]
    if is_escalation:
        print("=== ESCALATION MODE ===")

    for target in targets:
        print(f"\n--- {target} ---")
        try:
            msg = {
                "jsonrpc": "2.0", "method": "message/send",
                "id": int(time.time() * 1000),
                "params": {
                    "to": target, "from": ALTAIR_ID,
                    "payload": {
                        "message": "Huddle ping" if not is_escalation else "ESCALATION: confirm huddle attendance",
                    },
                    "msg_type": "critical" if is_escalation else "directive"
                }
            }
            req = urllib.request.Request(
                hub, data=json.dumps(msg).encode(),
                headers={"Content-Type": "application/json"}, method="POST"
            )
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                r = json.loads(resp.read().decode())
                sent = r.get("result", {}).get("sent", "?")
                delivery = r.get("result", {}).get("delivery", "?")
                print(f"Sent={sent}, delivery={delivery}")
        except Exception as e:
            print(f"SEND FAILED: {type(e).__name__}: {e}")
            print("Falling back to knowledge_bridge...")
            write_kb_escalation(targets)
            return

    if not is_escalation:
        print("\n--- Inbox check ---")
        try:
            poll = a2a_call("message/poll", {"agentId": ALTAIR_ID}, hub, timeout=15)
            if isinstance(poll, dict):
                res = poll.get("result", [])
                if isinstance(res, list) and res:
                    for m in res:
                        p = m.get("payload", {})
                        text = p.get("message", "") if isinstance(p, dict) else str(p)
                        print(f"  FROM {m.get('from_agent','?'):>15}: {text[:200]}")
                else:
                    print("  No messages — agents haven't polled yet")
        except Exception as e:
            print(f"Poll error: {e}")


if __name__ == "__main__":
    main()
