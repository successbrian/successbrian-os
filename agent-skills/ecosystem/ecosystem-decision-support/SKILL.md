---
name: ecosystem-decision-support
title: Ecosystem Decision Support
description: Build analysis tools querying ecosystem data for decisions.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Decision Support

Brian's directive: build analysis tools querying ecosystem data for decisions.
NOT revenue tracking (per Brian's directive). NOT huddle tasks (that's another system).

## Trigger

Brian asks to build analysis tools for ecosystem health, integrate SBOS data into Altair's decision pipeline, create scripts querying ecosystem databases, or analyze ecosystem needs.

## Analysis Engine Pattern

`/home/successbrian/scripts/ecosystem_analysis.py` — queries node status, assets (owned/deployed/utilization/deployable), inference capacity, infrastructure status. Outputs structured JSON with node_inventory, asset_status, deployment analysis, inference map, DECISIONS_NEEDED. Writes KB snapshots to knowledge_bridge.

### Node Inventory (NOT revenue)
- alpha-01: K11-Alpha, active, carrying ecosystem load. PROBLEM: overloaded, need to relieve ASAP.
- Node Zero: Hostinger VPS, planned phase-out. PROBLEM: what runs here needs to migrate.
- gamma-01: offline 77+ days. PROBLEM: mostly unreliable, recover or decommission.
- dealsdesk-01: healthy, low load, high throughput.

### Asset Status (what we own)
- Summary: deployed count, parts_received, procurement, planned
- Deployed: actual hardware live with utilization details
- Parts Received: hardware waiting for assembly
- Procurement: buying hardware
- Planned: concepts without build templates

### Deployment (positioning for future)
- Owned + Deployed + Utilization: what's running, what services it serves
- Owned + Deployable but NOT Deployed: ready to go but not active - potential moves
- Owned + NOT Deployable: need a plan to get deployable

### Service-to-Instance Linking (CRITICAL)
node_services.node_name and build_instances.build_name use DIFFERENT names. Services list "Node Echo", "Precision 3620", "DL380-Gen8-1" but build_instances has "DealsDesk", "K11 Alpha", "X79 Node 1". They don't join natively. ALTERNATIVE: match via build_systems (build_systems.build_name → node_services.node_name, then build_systems.id → build_instances.template_id or build_instances.id via build_systems mapping). WITHOUT this link, utilization always shows 0 for deployed assets. This is the #1 blocker for useful deployment analysis.

### Improvement Roadmap
When the system runs, it exposes these gaps. Track fixes in order:
1. Add node_name to build_instances (enables utilization tracking)
2. Add alpha-01 services to node_services (enables "what to move off alpha" analysis)
3. Reconcile duplicate build records (e.g., EPYC Tower in both build_instances and build_systems)
4. Document gamma's historical services (enables recover vs decommission)
5. Add deployed_services view joining build_instances + node_services by hostname

### Data Sources (psql to ecosystem_central)
- Nodes: `public.node_performance` (node_id, node_type, status, current_load, max_concurrent, total_graded, avg_confidence)
- Assets: `public.build_instances` (id, build_name, build_type, status, build_stage, spec_json)
- Services: `public.node_services` (node_name, service_name, service_category, port, status)
- Hardware: `public.build_systems`, `public.build_instances`
- X79: `public.x79_cluster_build_plan` (component, qty_needed, qty_on_hand)
- Content: `dealsdesk.content_pipeline` (status, count)
- Ollama: `ollama list` and `ollama ps` CLI
- KB unread: `public.second_brain` (access_count=0)

### Integration
Write to `public.knowledge_bridge` (target='altair', source='analysis-engine'), `public.second_brain`, `public.action_items`. Feed SBOS graph nodes/edges.

## Node Tracking (Daily)
Run daily: tailscale status gives canonical online/offline signal. Compare peer list against known nodes. Auto-discover new peers (new nodes come online = new nodes in analysis). Remove offline nodes (node goes offline = removed from analysis). Map tailscale peer names to internal node IDs via canonical mapping table.

### Tailscale Node Discovery
- `tailscale status` lists all peers with online/offline status and last_seen timestamps
- Current known nodes: alpha-01/K11-Alpha (this machine, 100.118.53.47), srv1485029/Node Zero (Hostinger VPS, 100.118.196.66), gamma-01 (offline since Jul 4), F4 (offline), M1-MAC-MINI (offline/building)
- New peers auto-discovered in daily run; stale peers removed after threshold (e.g., 7 days no contact)
- Tailscale peer names do NOT match internal node IDs - maintain mapping in knowledge_bridge or a dedicated table

## Node Tracking (Daily)
Run daily: tailscale status gives canonical online/offline signal. Compare peer list against known nodes. Auto-discover new peers (new nodes come online = new nodes in analysis). Remove offline nodes (node goes offline = removed from analysis). Map tailscale peer names to internal node IDs via canonical mapping table.

### Tailscale Node Discovery
- `tailscale status` lists all peers with online/offline status and last_seen timestamps
- Current known nodes: alpha-01/K11-Alpha (this machine, 100.118.53.47), srv1485029/Node Zero (Hostinger VPS, 100.118.196.66), gamma-01 (offline since Jul 4), F4 (offline), M1-MAC-MINI (offline/building)
- New peers auto-discovered in daily run; stale peers removed after threshold (e.g., 7 days no contact)
- Tailscale peer names do NOT match internal node IDs - maintain mapping in knowledge_bridge or a dedicated table

## Pitfalls

### Colibri Model Discipline (CRITICAL)
ONLY Brian-confirmed Colibri models: Qwen3.6 35B-A3B, DeepSeek V4 Flash 284B, GLM-5.2 744B, Kimi K3 2.8T, Inkling 975B. Never reference OLMoE 7B — in Colibri docs but rejected by Brian.

### Scope Discipline (CRITICAL)
NOT revenue tracking. NOT huddle tasks. User explicit directive: "what i'm asking you to build is NOT worried about revenue" and "that is for another system, ok?" (huddle).

### Service-to-Instance Linking Gap (HIGH)
node_services.node_name ≠ build_instances.build_name. They use different naming conventions. Services use infrastructure hostnames ("Node Echo", "Precision 3620", "DL380-Gen8-1") while instances use friendly names ("DealsDesk", "K11 Alpha", "X79 Node 1"). Without a node_name column on build_instances, utilization tracking always returns 0 for deployed assets. This is the #1 blocker for deployment analysis. WORKAROUND: match via build_systems table which bridges both naming schemes.

### Brian Correction: One Question at a Time (CRITICAL)
When analysis reveals gaps or problems, ask Brian ONE question at a time. Wait for his answer before proceeding. Do not batch multiple questions. This was corrected mid-session (Sep 19) when 5 improvement items were produced and Brian said "please ask me questions one at a time."

### Brian Correction: One Question at a Time
When analysis reveals gaps or problems, ask Brian ONE question at a time, not multiple. Wait for his answer before proceeding. Do not batch questions. This was corrected mid-session (Sep 19) when the engine produced 5 improvement items and the user said "please ask me questions one at a time."

### DIMM Slot / Spec Verification
ALWAYS verify hardware specs with Brian. Databases contain conflicting specs across tables. Confirm canonical source before proceeding.

### Source of Truth
Every data point has ONE canonical location. Discrepancies between tables need Brian's confirmation.

### Duplicate Build Records
Some builds exist in both build_instances AND build_systems with different names (e.g., "EPYC Tower 3x B70" in instances vs "3-Node EPYC RPC Cluster" in systems). Reconcile to prevent double-counting in asset tracking.

### Verification Method
Ad-hoc verification via `tempfile.NamedTemporaryFile(prefix='hermes-verify-')` → execute via subprocess → `os.unlink()` cleanup. No test framework. Temp file confirmed deleted via ls after run.

### Auto-Verification Pattern
When the analysis script runs, a verification script runs simultaneously via tempfile:
1. Write test logic to `tempfile.NamedTemporaryFile(prefix='hermes-verify-', suffix='.py', delete=False)`
2. Execute via subprocess
3. Check results
4. `os.unlink()` the temp file
5. Confirm deletion via `ls /tmp/hermes-verify-*` (should fail)
This session produced 32-43 checks depending on version, ALL PASS, all temp files confirmed deleted.

## Pitfalls

### Auto-Verification Pattern
When the analysis script runs, a verification script runs simultaneously via tempfile:
1. Write test logic to `tempfile.NamedTemporaryFile(prefix='hermes-verify-', suffix='.py', delete=False)`
2. Execute via subprocess
3. Check results
4. `os.unlink()` the temp file
5. Confirm deletion via `ls /tmp/hermes-verify-*` (should fail)
This session produced 32-43 checks depending on version, ALL PASS, all temp files confirmed deleted.

## Improvement Roadmap
When the analysis engine runs, it exposes these data gaps. Track fixes in order:
1. Add `node_name` column to `build_instances` (enables utilization tracking - currently shows 0 for all deployed assets)
2. Add alpha-01 services to `node_services` (enables "what to move off alpha" analysis)
3. Reconcile duplicate build records across `build_instances` and `build_systems` (prevents double-counting)
4. Document gamma-01's historical services (enables recover vs decommission decision)
5. Add `deployed_services` view joining `build_instances` + `node_services` by hostname

## References
- `references/service-linking-pattern.md` - how to map node_services.node_name to build_instances when names differ
- `references/analysis-engine-architecture.md`
- `references/ecosystem-mapping-gap.md` - Sep 19 session finding: 7 data sources, no canonical join key; unified ecosystem map is #1 priority
- `references/node-tailscale-mapping.md` - tailscale peer to internal node ID mapping for daily auto-discovery
- `scripts/verify-ecosystem-analysis.py` - ad-hoc verification via tempfile, subprocess, os.unlink
- `references/ecosystem-mapping-gap.md` - Sep 19 session finding: 7 data sources, no canonical join key; unified ecosystem map is #1 priority