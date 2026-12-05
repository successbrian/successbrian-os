#!/usr/bin/env python3
"""Redis Inbox → A2A Bridge — reads successbrian:inbox:* and forwards to A2A hub.

When Brian replies to a Telegram message, successbrian-svc writes the reply to
successbrian:inbox:<agent> in Redis. This daemon polls those inboxes and forwards
each reply to the A2A hub so the target agent actually receives it.

Double-forks to daemonize (Hermes won't SIGTERM the detached child).
Logs to /tmp/redis-inbox-a2a-bridge.log
Systemd service: redis-inbox-a2a-bridge.service
"""

import redis
import json
import time
import urllib.request
import urllib.error
import os
import sys
from datetime import datetime

REDIS_HOST = "127.0.0.1"
REDIS_PORT = 6379
REDIS_PASS = os.environ.get("REDIS_PASS", "RedisA2A2026SecurePass")
A2A_HUB = os.environ.get("A2A_HUB", "http://100.118.196.66:18087")
MY_AGENT_ID = os.environ.get("BRIDGE_AGENT_ID", "altair")
POLL_INTERVAL = 3
LOG_FILE = "/tmp/redis-inbox-a2a-bridge.log"

# Map short agent names (from Telegram reply routing) to A2A hub agent IDs
AGENT_MAP = {
    "meghan": "meghan-alpha",
    "altair": "altair",
    "dealsdesk": "dealsdesk",
    "lyra": "lyra",
    "vera": "vera",
    "oliabo-edina": "oliabo-edina",
    "oliabo-atlanta": "oliabo-atlanta",
    "oliabo-chicago": "oliabo-chicago",
    "oliabo-mankato": "oliabo-mankato",
    "oliabo-nashville": "oliabo-nashville",
    "oliabo-rochester": "oliabo-rochester-scout",
    "oliabo-worthington": "oliabo-worthington",
    "oliabo-drjerry": "oliabo-drjerry-zoom",
    "real-estate": "real-estate-lead",
}

_r = None


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def get_redis():
    global _r
    if _r is None:
        _r = redis.Redis(
            host=REDIS_HOST, port=REDIS_PORT, password=REDIS_PASS,
            decode_responses=True, socket_connect_timeout=3, socket_timeout=3,
        )
    return _r


def a2a_rpc(method, params=None):
    body = json.dumps({
        "jsonrpc": "2.0",
        "method": method,
        "params": params or {},
        "id": int(time.time() * 1000),
    }).encode()
    try:
        req = urllib.request.Request(
            A2A_HUB, data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode()[:200]}"}
    except Exception as e:
        return {"error": str(e)}


def main():
    log("Starting — Redis inbox → A2A hub bridge")
    log(f"  Redis: {REDIS_HOST}:{REDIS_PORT}")
    log(f"  A2A Hub: {A2A_HUB}")
    log(f"  Bridge agent ID: {MY_AGENT_ID}")

    result = a2a_rpc("agents/list")
    if "error" in result:
        log(f"  A2A hub FAILED: {result['error']}")
    else:
        agents = result.get("result", {}).get("agents", {})
        log(f"  A2A hub OK — {len(agents)} agents")

    while True:
        try:
            r = get_redis()
            keys = r.keys("successbrian:inbox:*")

            for key in keys:
                agent = key.split(":")[-1]
                if not agent or agent == MY_AGENT_ID:
                    continue

                a2a_agent = AGENT_MAP.get(agent, agent)

                msgs = r.lrange(key, 0, -1)
                if not msgs:
                    continue

                r.delete(key)
                log(f"Inbox {key}: {len(msgs)} msgs -> A2A agent '{a2a_agent}'")

                for raw in msgs:
                    try:
                        reply = json.loads(raw)
                        text = reply.get("text", "")
                        reply_to = reply.get("reply_to", "")

                        # A2A hub requires payload dict, not flat message string
                        result = a2a_rpc("message/send", {
                            "from": MY_AGENT_ID,
                            "to": a2a_agent,
                            "message": f"[BRIAN REPLY] {text}",
                            "payload": {
                                "text": text,
                                "reply_to": reply_to or "",
                                "from": "brian",
                            },
                        })

                        if "error" in result:
                            log(f"  FAILED to {a2a_agent}: {result['error']}")
                        else:
                            log(f"  Routed to {a2a_agent}: {text[:60]}")

                    except json.JSONDecodeError as e:
                        log(f"  Bad JSON: {raw[:100]}")

            time.sleep(POLL_INTERVAL)

        except redis.exceptions.ConnectionError:
            log("Redis lost, reconnecting...")
            _r = None
            time.sleep(5)
        except Exception as e:
            log(f"Error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    # Double-fork daemonize so Hermes doesn't SIGTERM the child
    pid = os.fork()
    if pid > 0:
        sys.exit(0)  # parent exits immediately
    os.setsid()
    pid = os.fork()
    if pid > 0:
        sys.exit(0)  # second parent exits

    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Daemon started (PID {os.getpid()})\n")

    main()
