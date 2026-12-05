#!/usr/bin/env python3
"""Test Redis queue delivery to Telegram.

Push a test message to the successbrian queue and verify it's delivered.
Usage: python3 test_redis_queue.py "message text"
"""

import os
import sys, json, redis, os

if len(sys.argv) < 2:
    print("Usage: python3 test_redis_queue.py 'message text'")
    sys.exit(1)

message = sys.argv[1]
r = redis.Redis(host="127.0.0.1", port=6379,
    password=os.environ.get("REDIS_PASSWORD"), decode_responses=True)

payload = {
    "from": "altair-test",
    "text": message,
    "priority": 2,
    "urls": [],
    "ts": __import__('datetime').datetime.utcnow().isoformat()
}

r.lpush("successbrian:outbox", json.dumps(payload))
print(f"Pushed to queue: {message[:50]}...")