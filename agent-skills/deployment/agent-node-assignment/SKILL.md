---
name: agent-node-assignment
description: Assign Hermes agents to nodes based on workload class.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Agent-to-Node Assignment Policy

This skill defines the placement of Hermes agents across the hardware fleet based on workload profiles, resource requirements, and isolation needs. It encodes the decisions made during the August 2026 ecosystem planning session.

## Agent Workload Classes

| Class | Agents | Resource Profile | Primary Constraint |
|-------|--------|------------------|---------------------|
| **Control Plane** | altair, meghan-alpha | Low CPU, low RAM, high uptime, network hub | Needs stable DB and A2A hub access |
| **Gateway/API** | dealsdesk, trafficstreemz | High network I/O, moderate CPU, DB writes | Needs public-facing ports, scraping, Telegram |
| **Enrichment Pipeline** | oliabo-edina, vera, gotbackup | High CPU (batch), moderate RAM, DB reads/writes | Sensitive to CPU contention, benefits from dedicated cores |
| **Database** | (shared) | High RAM, high disk I/O, connection pooling | Requires fast storage, large RAM pool |

## Node Inventory (As of August 2026)

| Node | Role | Specs | Assigned Agents |
|------|------|-------|-----------------|
| **DL380-1** | Control Plane + Primary DB | 128GB DDR3, 40 threads, NVMe RAID | altair, meghan-alpha, A2A hub, PostgreSQL primary |
| **DL380-2** | Worker Pool | 128GB DDR3, 40 threads, NVMe RAID | vera, oliabo-edina, gotbackup, trafficstreemz |
| **Precision 3620** | Dedicated Gateway | Xeon E3-1220 v5, 16GB DDR4 | dealsdesk (Telegram, eBay, scraping, pricing) |
| **K11-Alpha** | Cognitive Inference | 90GB DDR5, Radeon 780M (16GB VRAM) | Ollama (qwen2.5:14b, gemma4:12b) – no agents |
| **K11-Bravo** | Cognitive Inference | 90GB DDR5, Radeon 780M (16GB VRAM) | Ollama (qwen2.5:14b, gemma4:12b) – no agents |
| **F2** | Cognitive Inference (Legacy) | CPU only | Ollama (qwen2.5:14b, gemma4:12b) – no agents |
| **Aoostar #1** | Penny Inference (Dedicated 8k) | 24GB LPDDR5X, Radeon 680M (16GB UMA) | 2× penny workers (qwen2.5:7b Q6_K, 8k context) |
| **Aoostar #2** | Penny Inference (Hybrid) | 24GB LPDDR5X, Radeon 680M (16GB UMA) | 2× penny workers (8k) + on-demand 32k worker |

## Assignment Rules

1. **Control Plane Agents** (altair, meghan-alpha) → DL380-1  
   - Requires direct access to PostgreSQL and A2A hub for orchestration.

2. **Gateway Agents** (dealsdesk) → Precision 3620  
   - Isolates scraping/Telegram/eBay traffic from control plane.  
   - Telegram bot token configured in dealsdesk profile.

3. **Worker Agents** (vera, oliabo-edina, gotbackup, trafficstreemz) → DL380-2  
   - Batch-oriented CPU workloads benefit from dedicated worker pool.  
   - trafficstreemz may also run on DL380-2 due to similar profile.

4. **Penny Workers** → Aoostars  
   - Aoostar #1: Runs two penny-8k workers 24/7 (high-volume grunt work).  
   - Aoostar #2: Runs two penny-8k workers most of the time; switches to penny-32k mode on demand for eBay full-page parses, datasheets, multi-listing compares.  
   - Context size controlled per-request via `n_ctx` parameter to llama.cpp server.

5. **Inference Models** → K11-Alpha/Bravo/F2/Aoostars  
   - No Hermes agents run on inference nodes; they serve model requests via A2A.  
   - Aoostars are inference-only per user directive.

## Deployment Steps

1. **Prepare Nodes**  
   - Install Ubuntu 22.04 LTS (or matching existing).  
   - Install Tailscale for mesh networking (`tailscale up --accept-routes`).  
   - Install llama.cpp server (build with HIPBLAS for ROCm support on Aoostars).  
   - Create systemd service for llama.cpp with appropriate `--parallel` and `-c` flags.

2. **Configure Hermes Profiles**  
   - For each agent, set `model.provider: ollama` and `model.base_url: http://<node>.tailnet:11434/v1`.  
   - Adjust `model.max_tokens` and `model.temperature` per agent needs (penny: temp 0.1, max_tokens 8192/32768).  
   - Set `agent_id` and register with A2A hub via JSON-RPC `agents/register`.

3. **Start Services**  
   - Start llama.cpp server on each node.  
   - Start Hermes gateway (`hermes --profile <name> gateway start`).  
   - Verify A2A registration: `curl -X POST http://100.118.196.66:18087/ -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'`.

4. **Validate**  
   - Submit a test task via agent (e.g., `oliabo-edina` enrichment request).  
   - Check logs on target Aoostar for llama.cpp invocation.  
   - Confirm result returns to agent via A2A.

## Pitfalls to Avoid

- **Do not run agents on Aoostars, K11, or F2** – these are inference-only per user directive.  
- **Do not exceed 2 concurrent penny-8k workers per Aoostar** – VRAM budget (16GB UMA) allows only 2× Q6_K workers at 8k context with q4_0 KV cache.  
- **Do not set `n_ctx` > 32768** – exceeds model capability and causes OOM.  
- **Do not forget to set `temperature: 0.1`** for deterministic grunt work; higher temperatures increase variability and break extraction tasks.  
- **Do not deploy dealsdesk gateway on DL380** – user requires dedicated Precision 3620 for isolation.

## References

- See `references/agent-node-assignment-aug2026.md` for session-specific justification and DB queries.
- See `templates/llama-server-systemd.service` for example systemd unit file.
- See `scripts/validate-penny-deployment.sh` for verification script.