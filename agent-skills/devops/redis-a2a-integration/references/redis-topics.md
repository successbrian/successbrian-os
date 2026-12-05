# Redis Topics Configuration

## Current Infrastructure Status

**Redis Access:**
- Host: `localhost` (via SSH tunnel from K11-Alpha)
- Port: 6379
- Auth: None configured

**Connection test:**
```bash
ssh -L 6379:127.0.0.1:6379 root@100.118.196.66 'redis-cli ping'
# Expected: PONG
```

## Recommended Topic Structure

| Topic | Purpose | Subscribers | Message Types |
|-------|---------|-------------|---------------|
| `brian` | Brian's direct channel | All agents (optional) | report, alert, summary |
| `oliabo` | Oliabo city scouts campaign | oliabo-lead, oliabo-edina, oliabo-chicago, oliabo-atlanta, oliabo-nashville, etc. | task, report, directive |
| `meghan` | CEO coordination | meghan-alpha, altair, all direct reports | directive, status, escalation |
| `vera` | Enrichment pipeline | vera, enrichment-workers | task, result, alert |
| `lyra` | Analytics/aggregation | lyra, watchdogs | report, health, metrics |
| `dealsdesk` | Flipping/sourcing | dealsdesk, graders, scanners | task, offer, report |
| `alerts` | Critical system alerts | All watchdogs, brian | alert, error, restart |
| `tasks` | Generic task queue | Worker pool | task, assign, complete |
| `knowledge` | AnythingLLM sync | All agents | insight, update, query |

## Redis ACL Configuration (when auth is enabled)

```
# User for topic-based access
user altair on >password123 ~* &* +@all

# Topic-specific channels (Redis 6.2+ patterns)
# oliabo:* pattern for Oliabo sub-topics
# meghan:* pattern for CEO directives
```

## SSH Tunnel Setup (Recommended)

From K11-Alpha:
```bash
# Create persistent tunnel
ssh -fNL 6379:127.0.0.1:6379 root@100.118.196.66 -N

# Verify
redis-cli -h localhost -p 6379 ping
# Should return: PONG
```

## Alternative: Network Binding

On Node Zero, edit `/etc/redis/redis.conf`:
```
bind 0.0.0.0
protected-mode no
```

Then restart Redis:
```bash
systemctl restart redis-server
```

## Topic Message Schema

```json
{
  "sender": "agent-name",
  "timestamp": "2026-07-15T21:45:00Z",
  "type": "report|task|alert|heartbeat|directive|result",
  "topic": "topic-name",
  "payload": {
    "subject": "Brief description",
    "body": "Full message content",
    "metadata": {
      "priority": "normal|high|urgent",
      "ttl": 3600,
      "correlation_id": "optional-tracking-id"
    }
  }
}
```

## A2A Hub Status

**CRITICAL:** A2A Hub is NOT RUNNING on Node Zero.

Before Redis migration, ensure:
1. A2A Hub restored at `http://100.118.196.66:18087`
2. Altair A2A bridge pointing to correct address
3. PostgreSQL `memory_writer` auth fixed

## Integration with Existing Systems

### AnythingLLM Workspace Mapping
- `oliabo` → `oliabo-campaign` workspace (id=11)
- `dealsdesk` → `dealsdesk` workspace (id=7)
- `brian` → `agent-ecosystem` workspace (id=8)

### n8n Workflow Triggers
- Redis Pub/Sub → n8n webhook endpoint
- n8n → Redis publish results