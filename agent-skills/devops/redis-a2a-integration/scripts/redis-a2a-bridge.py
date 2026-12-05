#!/usr/bin/env python3
"""
Redis-A2A Bridge — Bidirectional messaging between Redis pub/sub and A2A hub

This script provides dual-publish capability during the Redis migration period:
- Messages published to Redis topics are forwarded to A2A hub (backward compatibility)
- Messages received from A2A hub are published to Redis topics (forward compatibility)

Usage:
    python3 redis-a2a-bridge.py [--redis-host HOST] [--a2a-url URL]

Environment Variables:
    REDIS_HOST: Redis server host (default: localhost via SSH tunnel)
    REDIS_PORT: Redis server port (default: 6379)
    REDIS_PASSWORD: Redis password (optional)
    A2A_HUB: A2A hub URL (default: http://100.118.196.66:18087)
"""

import json
import os
import redis
import threading
import time
import urllib.request
from datetime import datetime

# Configuration
REDIS_HOST = os.environ.get('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.environ.get('REDIS_PORT', 6379))
REDIS_PASSWORD = os.environ.get('REDIS_PASSWORD', None)
A2A_HUB = os.environ.get('A2A_HUB', 'http://100.118.196.66:18087')

# Connect to Redis
try:
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, password=REDIS_PASSWORD, decode_responses=True)
    r.ping()
    print(f"[Redis-A2A Bridge] Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
except Exception as e:
    print(f"[Redis-A2A Bridge] Failed to connect to Redis: {e}")
    exit(1)

# Topic mapping for A2A → Redis conversion
A2A_TO_TOPIC = {
    'meghan-alpha': 'meghan',
    'altair': 'brian',
    'dealsdesk': 'dealsdesk',
    'vera': 'vera',
    'lyra': 'lyra',
}

# Topic mapping for Redis → A2A conversion (reverse)
TOPIC_TO_A2A = {v: k for k, v in A2A_TO_TOPIC.items()}
TOPIC_TO_A2A['alerts'] = 'brian'  # Alerts go to Brian
TOPIC_TO_A2A['tasks'] = 'brian'   # Tasks go to Brian

def a2a_call(method, params=None, timeout=10):
    """Make a JSON-RPC call to the A2A hub."""
    body = {'jsonrpc': '2.0', 'method': method, 'id': int(time.time() * 1000)}
    if params:
        body['params'] = params
    data = json.dumps(body).encode('utf-8')
    try:
        req = urllib.request.Request(A2A_HUB, data=data,
                                     headers={'Content-Type': 'application/json'},
                                     method='POST')
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        return {'error': str(e)}

def publish_redis_to_a2a(topic, message):
    """Forward Redis message to A2A hub."""
    # Determine recipient based on topic
    recipient = TOPIC_TO_A2A.get(topic, 'brian')  # Default to brian
    
    payload = message.get('payload', {})
    a2a_msg = {
        'to': recipient,
        'from': message.get('sender', 'redis-bridge'),
        'payload': payload,
        'msg_type': message.get('type', 'message')
    }
    
    result = a2a_call('message/send', a2a_msg)
    if 'error' in result:
        print(f"[Bridge] A2A send error: {result['error']}")
    return result

def publish_a2a_to_redis(sender, message_data):
    """Forward A2A message to Redis topic."""
    # Determine topic based on sender
    topic = A2A_TO_TOPIC.get(sender, 'brian')  # Default to brian
    
    # Build Redis message
    redis_msg = {
        'sender': sender,
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'type': message_data.get('msg_type', 'message'),
        'topic': topic,
        'payload': message_data.get('payload', {})
    }
    
    r.publish(topic, json.dumps(redis_msg))
    print(f"[Bridge] Forwarded A2A message from {sender} to Redis topic '{topic}'")
    return redis_msg

def redis_listener():
    """Listen for messages on Redis pub/sub channels."""
    pubsub = r.pubsub()
    # Subscribe to all topics
    topics = ['brian', 'oliabo', 'meghan', 'vera', 'lyra', 'dealsdesk', 'alerts', 'tasks']
    pubsub.subscribe(*topics)
    
    print(f"[Bridge] Listening on Redis topics: {topics}")
    
    for message in pubsub.listen():
        if message['type'] == 'message':
            topic = message['channel']
            data = json.loads(message['data'])
            print(f"[Bridge] Redis message on '{topic}' from {data.get('sender')}")
            publish_redis_to_a2a(topic, data)

def a2a_poller():
    """Poll A2A hub for messages and forward to Redis."""
    while True:
        try:
            # Poll for messages addressed to bridge
            result = a2a_call('message/poll', {'agent_id': 'altair'})
            
            if 'result' in result:
                messages = result['result']
                if isinstance(messages, list):
                    for msg in messages:
                        sender = msg.get('from', 'unknown')
                        payload = msg.get('payload', {})
                        publish_a2a_to_redis(sender, payload)
                        # Ack the message
                        a2a_call('message/ack', {'agent_id': 'altair', 'message_id': msg.get('id')})
            
            time.sleep(10)  # Poll every 10 seconds
        except Exception as e:
            print(f"[Bridge] A2A poll error: {e}")
            time.sleep(30)

def main():
    """Main entry point."""
    print(f"[Redis-A2A Bridge] Starting...")
    print(f"  Redis: {REDIS_HOST}:{REDIS_PORT}")
    print(f"  A2A Hub: {A2A_HUB}")
    
    # Start Redis listener in background
    redis_thread = threading.Thread(target=redis_listener, daemon=True)
    redis_thread.start()
    
    # Start A2A poller in background
    a2a_thread = threading.Thread(target=a2a_poller, daemon=True)
    a2a_thread.start()
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n[Bridge] Shutting down...")

if __name__ == '__main__':
    main()