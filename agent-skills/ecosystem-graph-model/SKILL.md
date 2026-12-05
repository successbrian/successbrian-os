---
name: ecosystem-graph-model
description: Model the SuccessBrian ecosystem as a directed labeled graph
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Graph Model

## Core Concept

Brian’s world is a **graph, not a tree**. Activities serve multiple purposes (e.g., blogging generates leads *and* affiliate income, DealsDesk does deal sourcing *and* infrastructure work). The graph model captures this via:

- **Nodes** (`ecosystem_central.graph_nodes`): each has a `kind` (activity, revenue_stream, operation, build, gate, audience, campaign, channel, content) and a `name`.
- **Edges** (`ecosystem_central.graph_edges`): directed, labeled with an `edge_type` from the set {feeds, monetizes, depends_on, blocked_by, runs_through}. Optional `weight`, `confidence`, and `notes`.

## Common Queries

### What feeds Revenue?
```sql
SELECT gn.name AS source
FROM ecosystem_central.graph_edges ge
JOIN ecosystem_central.graph_nodes gn ON ge.from_node_id = gn.id
JOIN ecosystem_central.graph_nodes gt ON ge.to_node_id = gt.id
WHERE ge.edge_type = 'feeds' AND gt.name = 'Revenue';
```

### What does a specific node feed?
```sql
SELECT gt.name AS target
FROM ecosystem_central.graph_edges ge
JOIN ecosystem_central.graph_nodes gn ON ge.from_node_id = gn.id
JOIN ecosystem_central.graph_nodes gt ON ge.to_node_id = gt.id
WHERE ge.edge_type = 'feeds' AND gn.name = 'Oliabo';
```

### What gates a campaign?
```sql
SELECT gn.name AS gate
FROM ecosystem_central.graph_edges ge
JOIN ecosystem_central.graph_nodes gn ON ge.from_node_id = gn.id
JOIN ecosystem_central.graph_nodes gt ON ge.to_node_id = gt.id
WHERE ge.edge_type = 'blocked_by' AND gt.name = 'Blogging Campaign';
```

### Multi‑purpose node example
A node like `Blogging` may have:
- `Blogging` `feeds → Revenue` (affiliate income)
- `Blogging` `feeds → Audience/Leads` (lead generation)

## When to Use

- Planning new initiatives: see what already feeds or depends on the proposed node.
- Diagnosing bottlenecks: look for `blocked_by` edges.
- Understanding revenue streams: trace `feeds → Revenue` paths.
- Evaluating channel effectiveness: see what content they `runs_through` to and what campaigns that content `feeds →`.

## Pitfalls

- **Do not assume a tree.** A node can have multiple parents and multiple children of different edge types.
- **Edge types matter.** `feeds` is not the same as `monetizes` or `depends_on`.
- **Direction matters.** `A feeds B` means A provides something to B, not the reverse.
- **Stale data.** The graph reflects the last known state; verify with live sources if making operational decisions.

## Reference

See `references/graph_pose_session_2026-09-13.md` for the session where this model was articulated and the initial node/edge counts were recorded.

## Automation Hint

You can expose a simple API or view that returns the graph in JSON for dashboards or agent consumption.