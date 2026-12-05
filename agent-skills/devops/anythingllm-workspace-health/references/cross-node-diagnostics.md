# Cross-Node AnythingLLM Diagnostics

How to diagnose when an agent on another node (e.g., Mavity-Zero on node-zero) reports AnythingLLM is broken.

## Deployment Reality (Aug 10, 2026)

**AnythingLLM runs ONLY on K11-Alpha.** It does NOT run on node-zero or any other node.

```
K11-Alpha (100.118.53.47 tailscale)     Node-Zero / srv1485029 (100.118.196.66 tailscale)
──────────────────────────────────     ──────────────────────────────────────────────
✅ AnythingLLM :3001 (listens on *)     ❌ AnythingLLM :3001 — NOT INSTALLED
✅ Postgres (leads_db)                  ✅ A2A Hub :18087 (python3 process)
✅ Ollama                               ✅ SearXNG :8888 (Docker)
✅ All Hermes profiles                  ✅ Mavity-Zero agent
```

## Diagnostic Sequence

When an agent on node-zero says AnythingLLM is broken:

### Step 1: Verify AnythingLLM on K11 is healthy

```bash
# Local service check
systemctl is-active anythingllm.service
curl -s -o /dev/null -w "%{http_code}" http://localhost:3001/api/ping
# Expected: active + 200

# Verify it's listening on all interfaces (not just localhost)
ss -tlnp | grep 3001
# Expected: *:3001 (not 127.0.0.1:3001)
```

### Step 2: Verify tailscale reachability from K11 to node-zero

```bash
tailscale status
# Note the tailscale IPs:
#   k11-alpha = 100.118.53.47
#   srv1485029 = 100.118.196.66 (this IS node-zero / A2A hub host)

# Test node-zero reachability
curl -s -o /dev/null -w "%{http_code}" --connect-timeout 3 http://100.118.196.66:18087/
# Expected: 200 (A2A hub responds)

# Test if node-zero has AnythingLLM (it shouldn't)
curl -s -o /dev/null -w "%{http_code}" --connect-timeout 3 http://100.118.196.66:3001/api/ping
# Expected: 000 (no service on port 3001)
```

### Step 3: Confirm the cross-node path

```bash
# AnythingLLM on K11 IS reachable at tailscale IP from other nodes
curl -s -o /dev/null -w "%{http_code}" http://100.118.53.47:3001/api/ping
# Expected: 200

# Test API access with the altair-upload key
curl -s -H "Authorization: Bearer 491DN2G-KGR4WP8-NSET7BH-GX0V6VG" \
  http://100.118.53.47:3001/api/workspaces | python3 -m json.tool | head -5
```

### Step 4: Check A2A hub agent registration

```bash
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | python3 -m json.tool
```

### Step 5: Message the confused agent via A2A

```bash
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/send","params":{"from":"altair","to":"<agent-id>","content":"What URL/IP are you using for AnythingLLM? What response do you get?","type":"directive"},"id":<unique_id>}'
```

## Root Cause: Wrong Hostname/IP

The most likely cause of "AnythingLLM is broken" from a node-zero agent:

1. Agent is configured to hit `localhost:3001` — there's no AnythingLLM on node-zero
2. Agent is using a stale hostname that doesn't resolve from node-zero
3. Agent is using a LAN IP (10.0.0.x) that isn't routable from node-zero

**Fix:** The agent must use `http://100.118.53.47:3001` or `http://k11-alpha:3001` (tailscale hostname).

## Key A2A Hub Details

- Location: node-zero (srv1485029), NOT on K11
- URL: `http://100.118.196.66:18087/`
- Status endpoint: `GET /` returns `{"status":"ok","server":"node-zero-a2a","version":"3.0.0"}`
- Available RPC methods: `agents/list`, `message/send`
- NOT available: `agents/get`, `messages/list`, agent-specific REST endpoints

## Pitfall: Direct Ping Can Fail While Services Work

K11 cannot ping node-zero's IP (100% packet loss), but HTTP services (A2A hub on :18087, SearXNG on :8888) respond fine. This is likely tailscale ACLs or firewall rules, not a real connectivity problem. Trust `curl` results, not `ping`.
