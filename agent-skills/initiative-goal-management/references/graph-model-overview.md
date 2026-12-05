# Ecosystem Graph Model Overview

## Node Kinds
Each node in the `ecosystem_central.graph_nodes` table represents an entity in the ecosystem with a specific `kind`:

- **activity**: A distinct piece of work or effort (e.g., "Optimize Gamma connectivity to Alpha")
- **revenue_stream**: A source of income (e.g., "AI Appliance", "Hardware Flips")
- **operation**: Ongoing operational processes (e.g., "MSV Scraping Fleet", "Vera Enrichment Pipeline")
- **build**: A hardware or software build/deployment effort (e.g., "DL360 Upgrade", "GPU Fleet Deployment")
- **gate**: A condition or checkpoint that must be satisfied before work can proceed (e.g., "Revenue Gate", "Space Gate")
- **audience**: A target group for outreach or content (e.g., "Oliabo Leads", "GotBackup Prospects")
- **campaign**: A coordinated effort to achieve a specific objective (e.g., "Oliabo Monthly Signups", "Affiliate Launch Campaign")
- **channel**: A medium through which work flows or communication occurs (e.g., "Blogging", "Video", "Social", "Email")
- **content**: A reusable asset that feeds multiple channels or campaigns (e.g., "Blog Content", "Video Library", "Email Templates")

## Edge Types
Edges in `ecosystem_central.graph_edges` represent relationships between nodes with specific `edge_type`:

- **feeds**: One node provides resources, input, or output to another (e.g., "Revenue feeds Operations", "Oliabo feeds Network Marketing")
- **monetizes**: One node generates revenue from another (e.g., "Network Marketing monetizes Revenue", "Affiliate Marketing monetizes Revenue")
- **depends_on**: One node requires another to function or exist (e.g., "MSV Scraping depends on Proxmox Cluster", "Vera Enrichment depends on MSV output")
- **blocked_by**: One node prevents another from proceeding until a condition is met (e.g., "Revenue Gate blocks Oliabo Campaign", "Space Gate blocks Hardware Flips")
- **runs_through**: Work flows through a medium or process (e.g., "Blogging runs_through Content", "Email Outreach runs_through Email Channel")

## Common Patterns

### Revenue Flow
```
Revenue → feeds → [Income Stream Nodes]
[Income Stream Nodes] → monetizes → Revenue
```

### Content Creation & Distribution
```
[Channel Nodes] → runs_through → Content (shared asset)
Content → feeds → [Campaign Nodes]
[Campaign Nodes] → runs_through → Email Outreach channel
```

### Initiative → Goal → Project Hierarchy (in graph)
```
Initiative Node → feeds → Goal Node
Goal Node → feeds → Project Node
Project Node → feeds → Task Node (if modeled)
```

### Operational Dependencies
```
[Operational Node] → depends_on → [Infrastructure Node]
[Infrastructure Node] → blocked_by → [Resource Gate]
```

## Query Examples

### Find what feeds Revenue
```sql
SELECT gn.name AS source
FROM graph_edges ge
JOIN graph_nodes gn ON ge.from_node_id = gn.id
JOIN graph_nodes gt ON ge.to_node_id = gt.id
WHERE ge.edge_type = 'feeds' AND gt.name = 'Revenue';
```

### Find what a specific node feeds
```sql
SELECT gt.name AS target
FROM graph_edges ge
JOIN graph_nodes gn ON ge.from_node_id = gn.id
JOIN graph_nodes gt ON ge.to_node_id = gt.id
WHERE ge.edge_type = 'feeds' AND gn.name = 'Oliabo';
```

### Find what blocks a specific node
```sql
SELECT gn.name AS blocker
FROM graph_edges ge
JOIN graph_nodes gn ON ge.from_node_id = gn.id
JOIN graph_nodes gt ON ge.to_node_id = gt.id
WHERE ge.edge_type = 'blocked_by' AND gt.name = 'Oliabo Monthly Signups';
```