# Agent Communication Architecture — July 2026 Research

## The Problem: Synchronous A2A HTTP Doesn't Scale

Hermes A2A hub uses HTTP/JSON for agent-to-agent messaging. At 50+ messages/second, the bottleneck is:
- HTTP connection overhead (TCP handshake per message)
- JSON serialization/deserialization CPU cost
- Synchronous waiting — parent agents hang waiting for child responses

## The Solution: NATS + Async Callbacks

### NATS for Agent Messaging
- Single <20MB binary, install-and-forget
- Persistent TCP stream — no HTTP overhead per message
- Built-in pub/sub handles network interruptions gracefully
- Designed for distributed edge systems with flaky connections

### Redis for Task Queues
- Complementary to NATS, not competing
- Task Queue pattern: crons push request, single Worker Manager pulls one at a time
- Prevents API rate limit collisions from 25+ simultaneous crons
- Idempotency Keys (UUID) for crash recovery

### Async Handoff Pattern
- Fire-and-forget with webhooks/callbacks
- Altair sends task with `callback_url`, moves on immediately
- DealsDesk POSTs result when done
- Never let a parent agent hang waiting for a child

### Container Orchestration
- Docker Swarm over Nomad (too complex) or systemd (too fragile)
- Built into Docker, same docker-compose.yml files
- `docker swarm init` — one command for 4-node cluster

## Migration Path
1. Deploy NATS binary on Alpha
2. Add Redis for task queuing
3. Convert A2A HTTP calls to NATS pub/sub
4. Implement idempotency keys in task_state table
5. Add callback URLs to agent handoffs

## References
- NATS: https://nats.io
- Docker Swarm: https://docs.docker.com/engine/swarm/
