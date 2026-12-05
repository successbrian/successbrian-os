# OS Universal Utilities — SuccessBrian OS

Built 2026-07-30. Five universal ecosystem utilities that make the flywheel operational.

## Priority Order

| # | Utility | What It Does |
|---|---------|-------------|
| 1 | A2A Message Broker | Publish/subscribe on knowledge_bridge table. Any agent can publish to a topic, subscribe, and receive messages. Topics: intel, reflections, tasks, alerts, fleet-status. |
| 2 | Generalized Ingester/Router | Any agent dumps JSON → ingester picks it up → classifies intel type → routes to correct agent → unclassified → review queue. Configurable routing rules per ecosystem. |
| 3 | Fleet Monitor | Check which agents are online/offline. Flag agents offline >4 hours. Report fleet status. |
| 4 | Task Deduplication | SHA-256 hash check against shared `os_task_hashes` table. Prevent duplicate tasks across agents. |
| 5 | Verification Layer | Any agent can submit output for verification. Checks accuracy, tone compliance, no hype. Returns verified or flagged with issues. |

## A2A Message Broker

**File:** `/home/dealsdesk/scrapers/a2a_broker.py`

**Built on:** `knowledge_bridge` table in `ecosystem_central` DB (not a separate message bus).

**Topics:**
- `intel` — pricing signals, market data, scraped intel
- `reflections` — daily learnings, cross-agent insights
- `tasks` — actionable work items
- `alerts` — critical notifications
- `fleet-status` — agent health checks

**Key functions:**
- `publish(topic, message, source_agent)` — publish to a topic
- `subscribe(agent_name, topics)` — subscribe to topics
- `fetch_unread(agent_name)` — get unread messages for an agent
- `mark_read(message_id)` — mark a message as read
- `register_agent(agent_name, agent_type)` — register an agent in the broker
- `get_fleet_status()` — check which agents are online/offline

**CLI:**
```bash
python3 a2a_broker.py publish --topic intel --message "..." --source altair
python3 a2a_broker.py subscribe --agent oliabo-lead --topics intel,tasks
python3 a2a_broker.py fleet-status
python3 a2a_broker.py register --name dealsdesk --type vp
```

## Generalized Ingester/Router

**File:** `/home/dealsdesk/scrapers/os_router_generalized.py`

**Works with existing tables:** `os_ingester`, `os_review_queue`, `os_routing_rules`, `os_vp_agents` in `ecosystem_central`.

**Key functions:**
- `ingest_dump(source_agent, intel_type, body, subject)` — accept data from any agent
- `process_unrouted(ecosystem)` — match intel_type against routing rules, route to correct agent, send unclassified to review queue
- `add_routing_rule(intel_type, target_agent, urgency)` — configure routing per ecosystem
- `register_vp_agent(agent_name, agent_type, specialty)` — register VP agents
- `is_duplicate_task(task_data, task_type)` — SHA-256 dedup check
- `update_agent_status(agent_name, status)` — fleet monitoring
- `get_fleet_status(ecosystem)` — show online/offline agents
- `verify_output(output, checks)` — verify content for accuracy, tone, no hype

**CLI:**
```bash
python3 os_router_generalized.py init --ecosystem my-ecosystem
python3 os_router_generalized.py ingest --source agent-alpha --type pricing_intel --body '{"price": 3499}'
python3 os_router_generalized.py route --ecosystem my-ecosystem
python3 os_router_generalized.py rules --list
python3 os_router_generalized.py fleet --ecosystem my-ecosystem
python3 os_router_generalized.py dedup --data '{"type": "pricing"}'
python3 os_router_generalized.py verify --data '{"body": "test"}'
```

## Fleet Monitor

Built into `os_router_generalized.py` via `get_fleet_status()` and `update_agent_status()`.

- Tracks last_seen timestamp per agent
- Flags agents offline >4 hours
- Stores metadata (role, specialty, etc.)
- CLI: `python3 os_router_generalized.py fleet --ecosystem <name>`

## Task Deduplication

Built into `os_router_generalized.py` via `is_duplicate_task()`.

- SHA-256 hash of task JSON stored in `os_task_hashes` table
- Prevents duplicate tasks across agents
- Per-ecosystem isolation
- CLI: `python3 os_router_generalized.py dedup --data '{"type": "pricing"}'`

## Verification Layer

Built into `os_router_generalized.py` via `verify_output()`.

**Checks:**
- `accuracy` — detects unsourced or exaggerated claims
- `tone` — detects hype language (AMAZING, BEST, etc.)
- `no_hype` — detects ALL CAPS or excessive punctuation
- `completeness` — ensures required fields present
- `format` — validates JSON-serializable output

**CLI:**
```bash
python3 os_router_generalized.py verify --data '{"body": "test"}' --checks accuracy tone no_hype completeness
```

## Pitfall — Reddit RSS 429 from Cloud VPS

Reddit RSS feeds return 429 (Too Many Requests) from cloud VPS IPs in 2026. This is a network-level block, not just a rate limit. Aggressive pacing (sleep 65s) does NOT help because the IP itself is blocked. Solutions: OAuth2 authentication, proxy rotation, or remove Reddit from the aggregator and use YouTube + RSS news feeds instead.

**Lesson:** Before choosing a rate-limit fix, test whether the endpoint is accessible from the current IP at all. If both curl and Python requests return 429, the IP is blocked — pacing won't help.