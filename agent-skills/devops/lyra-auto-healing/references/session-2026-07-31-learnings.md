# Session Learnings — Jul 31, 2026

## Key Architecture Changes

### Routed Alerting
Lyra no longer broadcasts to everyone. The `lyra_router.py` module classifies issues into 19 categories and routes to only the responsible agents via `altair.knowledge_bridge`. No more `target='all'`.

### SBOS Integration
Lyra writes structured logs to `successbrian_os.logs` via `sbos_log()` instead of disk .log files. Registered as SBOS agent #12 in `successbrian_os.agents` with full metadata. Heartbeat updated every 30-minute cycle.

### Output-Based Monitoring
`goal_metrics.py` measures actual component output (tasks/hr, hit rates) rather than just checking if services are running. Uses `pipeline_metrics` table (NOT the old `pipeline_counters` which has a different schema owned by `memory_writer`).

### Debug Engine
`lyra_debug.py` provides active diagnostics — pattern matching against 10 diagnosis categories, knowledge base for known issues, journal capture, process state, DB stats, and network reachability.

## PITFALLS ENCOUNTERED

### Knowledge Bridge Urgency Constraint
The CHECK constraint only accepts `routine`, `important`, `critical`. Using `high`/`medium`/`low`/`normal` causes silent INSERT failures because `pg_query()` returns empty stdout on error.

### classify_issue() Lowercases Text
All regex patterns in `ISSUE_PATTERNS` must be lowercase. `[KPI]` in patterns fails because text is lowercased to `[kpi]`.

### Regex Wildcard Collisions
`throughput.*0` matched "0" in "50.0". Fixed to `throughput.*\b0\b`.

### SQL NULL vs String 'NULL'
Passing `'NULL'` as SQL string to jsonb fails. Must use unquoted NULL.

### Patch-Induced Variable Deletion
Replacing code blocks with `patch` deleted a `priorities = [...]` assignment. Always compile-test after patching.

### Gamma Node SSH
Gamma (100.118.196.67) blocks SSH by design. This does NOT mean Gamma is down. Use indirect checks only.

### MSV Cloudflare Death Loop
Firefox scrapers enter escalating cooldown when blocked. All 4 instances retry the same stuck task. Fixed with random jitter + task skip after 3 blocks + adaptive cooldown multipliers.

## NEW MODULES

- `lyra_router.py` — 19-category issue classifier and batched router
- `lyra_sbos.py` — SBOS integration (logs, agent registry, outbox, heartbeat, tasks)
- `lyra_debug.py` — Active diagnostics with 10-pattern knowledge base
- `goal_metrics.py` — Output-based KPI measurement engine
- `scraper_router.py` — Adaptive MSV load balancer with n8n integration
- `proxy_router.py` — Multi-IP via Tailscale SOCKS5 (Zero proxy ready)

## MODEL FLEET (LOCKED)
10 models: Penny, Morpheus, Shakespeare, Prometheus 32K, Prometheus 128K, Vision, Code, Embeddings, Router, Speech
