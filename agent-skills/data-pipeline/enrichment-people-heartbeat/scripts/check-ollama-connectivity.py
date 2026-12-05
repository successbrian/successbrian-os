#!/usr/bin/env python3
"""Pre-batch Ollama connectivity check — test /api/tags and /api/generate."""
import urllib.request
import json
import sys

def check_port(port):
    """Check if Ollama is responding on a port."""
    # Test /api/tags
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read())
            models = [m.get("name", "") for m in data.get("models", [])]
            has_7b = any("qwen2.5:7b" in m for m in models)
            print(f"  Port {port}: /api/tags OK — models: {models}")
    except Exception as e:
        print(f"  Port {port}: /api/tags FAIL — {e}")
        return False

    # Test /api/generate (the one that matters)
    try:
        payload = json.dumps({"model": "qwen2.5:7b", "prompt": "test", "stream": False}).encode()
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/generate", data=payload,
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read())
            resp_len = len(result.get("response", ""))
            print(f"  Port {port}: /api/generate OK — response length: {resp_len}")
            return True
    except Exception as e:
        print(f"  Port {port}: /api/generate FAIL — {e}")
        return False

print("=== Ollama Connectivity Check ===")
port_11434_ok = check_port(11434)
port_43255_ok = check_port(43255)

if port_11434_ok:
    print("\nPASS: Ollama 11434 ready for batch processing")
    sys.exit(0)
elif port_43255_ok:
    print("\nPASS: Ollama 11434 DEAD, 43255 ready (use OLLAMA_HOST override)")
    sys.exit(0)
else:
    print("\nFAIL: Neither Ollama port is responsive")
    sys.exit(1)
