#!/usr/bin/env python3
"""
A2A-Redis Bridge — Dual-publish pattern for migration
Allows messages to flow through both A2A hub and Redis during transition
"""
import json
import urllib.request
import time
from datetime import datetime
import redis

# Configuration
A2A_HUB = "http://100.118.196.66:18087"
REDIS_HOST = "100.118.196.66"
REDIS_PORT = 6379
REDIS_PASSWORD = "GET_FROM_BRIAN"  # TODO: Get from Brian

# Redis connection
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, password=REDIS_PASSWORD, decode_responses=True)

# Topic mapping (A2A recipient -> Redis topic)
A2A_TO_REDIS = {
    "brian": "brian",
    "meghan-alpha": "meghan",
    "dealsdesk": "dealsdesk",
    "vera": "vera",
    "lyra": "lyra",
    # Oliabo scouts map to oliabo topic
    "oliabo-edina": "oliabo",
    "oliabo-chicago": "oliabo",
    "oliabo-atlanta": "oliabo",
    "oliabo-nashville": "oliabo",
    "oliabo-duluth": "oliabo",
    "oliabo-mankato": "oliabo",
    "oliabo-atlanta": "oliabo",
    # Alerts go to alerts topic
    "watchdog-alpha": "alerts",
    "watchdog-node-zero": "alerts",
}

def a2a_call(method, params=None, timeout=10):
    """Make A2A JSON-RPC call"""
    body = {"jsonrpc": "2.0", "method": method, "id": int(time.time() * 1000)}
    if params:
        body["params"] = params
    
    req = urllib.request.Request(A2A_HUB, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"A2A error: {e}")
        return {}

def a2a_send(recipient, sender, message, msg_type="report"):
    """Send message via A2A hub"""
    params = {
        "to": recipient,
        "from": sender,
        "payload": {"message": message, "type": msg_type},
        "msg_type": msg_type
    }
    return a2a_call("message/send", params)

def redis_publish(topic, sender, msg_type, payload):
    """Publish message to Redis topic"""
    message = {
        "sender": sender,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "type": msg_type,
        "topic": topic,
        "payload": payload
    }
    r.publish(topic, json.dumps(message))
    return message

def dual_publish(recipient, sender, message, msg_type="report"):
    """
    Publish to both Redis and A2A (dual-publish pattern)
    
    Args:
        recipient: A2A recipient (e.g., "oliabo-edina")
        sender: Agent name
        message: Message content
        msg_type: report|task|alert|heartbeat
    """
    # 1. Publish to Redis (using mapped topic)
    redis_topic = A2A_TO_REDIS.get(recipient, recipient)
    redis_msg = redis_publish(redis_topic, sender, msg_type, 
                              {"subject": message[:100], "body": message})
    
    # 2. Forward to A2A hub (for backward compatibility)
    a2a_result = a2a_send(recipient, sender, message, msg_type)
    
    return {
        "redis": redis_msg,
        "a2a": a2a_result
    }

def redis_to_a2a(message):
    """Convert Redis message back to A2A format"""
    topic = message.get("topic", "brian")
    # Reverse map: find A2A recipient for topic
    for a2a_recipient, redis_topic in A2A_TO_REDIS.items():
        if redis_topic == topic:
            return {
                "to": a2a_recipient,
                "from": message.get("sender", "unknown"),
                "payload": message.get("payload", {}),
                "msg_type": message.get("type", "report")
            }
    return {"to": topic, "from": message.get("sender", "unknown"),
            "payload": message.get("payload", {}), "msg_type": "report"}

# Example usage
if __name__ == "__main__":
    # Test dual-publish
    result = dual_publish("oliabo-edina", "altair", "Found 5 cash buyers in Edina", "report")
    print(f"Dual-publish result: {json.dumps(result, indent=2)}")
    
    # Test Redis subscription
    def handle_redis_message(data):
        msg = json.loads(data)
        print(f"Redis received: {msg}")
    
    # Subscribe to brian topic
    pubsub = r.pubsub()
    pubsub.subscribe("brian")
    print("Subscribed to Redis 'brian' topic")