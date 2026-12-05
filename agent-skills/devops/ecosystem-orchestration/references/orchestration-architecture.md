# Agent Orchestration Architecture — July 2026
> Gemini Round 7 findings. Replace synchronous A2A HTTP with event-driven architecture.

## Current Bottleneck
- Synchronous HTTP/JSON A2A between agents — CPU-bound at 50+ msg/sec
- Cron collisions: 25+ crons fire simultaneously, both hit DeepSeek API
- Agents wait on agents — tight coupling, cascading failures
- Agent crash = lost work, potential duplicates

## Target Architecture

### Message Bus: NATS
- <20MB binary, built for distributed edge
- Persistent TCP stream (no HTTP per-message overhead)
- Handles network interruptions natively via pub/sub
- Lighter than Redis for messaging, lighter than RabbitMQ overall
- Use Redis alongside for task queues + caching (complementary, not competing)

### Container Orchestration: Docker Swarm
- Built into Docker — no extra install
- Simple CLI, cross-node container communication
- Health checks and rolling updates built in
- Nomad = too much YAML/HCL for solo dev
- Systemd alone = no health checks, fragile

### Task Recovery: Idempotency Keys + PostgreSQL State
- Every task gets UUID before start
- Agent claims task: `UPDATE tasks SET status='running', agent_id=X WHERE id=UUID`
- If agent crashes, next health check sees stale 'running', resets to 'pending'
- New agent resumes with same UUID — no duplicates

### Cron Collision Fix: Task Queue Pattern
- Crons push "Task Request" to Redis/NATS queue (don't execute directly)
- Single Worker Manager pulls from queue one at a time
- Never exceeds DeepSeek API rate limits regardless of cron count

### Agent Handoffs: Fire-and-Forget with Callbacks
- Parent sends task with `callback_url`, moves on immediately
- Child POSTs result to callback_url when done
- NO synchronous waits between agents
- 10-minute task completion = parent kept working the whole time

## Migration Path
1. Add NATS Docker container to swarm
2. Migrate agent message sending from A2A HTTP to NATS pub/sub
3. Add Redis for task queue
4. Refactor crons to push requests, not execute
5. Add idempotency keys to all task-creating code
