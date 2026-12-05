# Graph Model Session - 2026-09-13

## Summary
This session documented the breakthrough realization that Brian's world operates as a graph, not a tree. Activities serve multiple purposes simultaneously, and the previous tree-model (single parent per node) was causing confusion by amputating secondary purposes.

## Key Outcomes
1. Created `ecosystem_central.graph_nodes` table with 49 nodes
2. Created `ecosystem_central.graph_edges` table with 77 edges
3. Defined edge types: feeds, monetizes, depends_on, blocked_by, runs_through
4. Mapped core relationships:
   - Revenue → feeds → income-stream nodes (103 Income Streams, GotBackup, Oliabo, Network Marketing, etc.)
   - Channels → runs_through → Content (shared asset) → feeds → Campaigns
   - AnythingLLM Workspaces → feeds → Ecosystem Builds + Operations
   - Network marketing companies (Oliabo, GotBackup, etc.) → feeds → Revenue

## Node Counts by Kind (at session end)
- activity: 12
- revenue_stream: 8  
- operation: 6
- build: 5
- gate: 4
- audience: 3
- campaign: 3
- channel: 5
- content: 3

## Edge Type Distribution
- feeds: 32
- monetizes: 15
- depends_on: 8
- blocked_by: 12
- runs_through: 10

## Verification Queries
-- What feeds Revenue?
SELECT gn.name AS source FROM ecosystem_central.graph_edges ge 
JOIN ecosystem_central.graph_nodes gn ON ge.from_node_id = gn.id 
JOIN ecosystem_central.graph_nodes gt ON ge.to_node_id = gt.id 
WHERE ge.edge_type = 'feeds' AND gt.name = 'Revenue';

-- What does Oliabo feed?
SELECT gt.name AS target FROM ecosystem_central.graph_edges ge 
JOIN ecosystem_central.graph_nodes gn ON ge.from_node_id = gn.id 
JOIN ecosystem_central.graph_nodes gt ON ge.to_node_id = gt.id 
WHERE ge.edge_type = 'feeds' AND gn.name = 'Oliabo';

## Session Artifacts
- Memory log: `/home/successbrian/memory/2026-09-12.md` (contains the initial graph session from Sept 12)
- Ongoing work: MSV enrichment pipeline goals linked under Operations initiative (ID 14)
- Related initiative: network marketing (ID 13) for MLM companies