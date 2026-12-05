# AnythingLLM Workspace → money_flow Stream Mapping

**Pattern**: Audit actual AnythingLLM workspaces from SQLite, then map to the 4 canonical money_flow streams.

## Audit Actual Workspaces

```bash
# List all workspaces (names + slugs)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT id, name, slug FROM workspaces;"

# List documents per workspace (shows domain content)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT workspaceId, filename FROM workspace_documents;"
```

## Current 15 Workspaces (Aug 2026)

| ID | Name | Slug | Domain |
|----|------|------|--------|
| 1 | CryptoStreemz | cryptostreemz | MLM crypto platform |
| 2 | ContactFlowCRM | contactflowcrm | CRM product |
| 3 | Real Estate | real-estate | Tax liens, mobile homes |
| 4 | People Pipeline | people-pipeline | Lead enrichment |
| 5 | GotBackup | gotbackup | Affiliate backup service |
| 6 | Content & SEO | content-seo | Content strategy |
| 7 | DealsDesk | dealsdesk | Hardware sourcing/flipping |
| 8 | Agent Ecosystem | agent-ecosystem | Multi-agent orchestration |
| 9 | Hardware Fleet | hardware-fleet | Node infrastructure |
| 10 | Personal Finance | personal-finance | Budget tracking |
| 11 | Oliabo Campaign | oliabo-campaign | Oliabo funnel/outreach |
| 12 | Infrastructure & Nodes | infrastructure-nodes | Server provisioning |
| 13 | Oliabo Lead Gen | oliabo-lead-gen | Oliabo prospects |
| 14 | Oliabo Monolith | oliabo-monolith | Oliabo master docs |
| 15 | TrafficStreemz | trafficstreemz | Traffic generation |

## Canonical 4 money_flow Streams

| Stream | Tier | Workspaces (mapped) |
|--------|------|---------------------|
| `hardware_sourcing_flipping` | primary | `dealsdesk`, `hardware-fleet`, `infrastructure-nodes`, `agent-ecosystem` |
| `ai_appliance_value_stream` | primary | `dealsdesk`, `agent-ecosystem`, `content-seo`, `infrastructure-nodes` |
| `social_media_monetization` | secondary | `content-seo`, `agent-ecosystem`, `infrastructure-nodes` |
| `affiliate_sales` | support | `affiliate-promotion`, `content-seo`, `gotbackup`, `oliabo-campaign`, `oliabo-lead-gen`, `oliabo-monolith`, `cryptostreemz`, `trafficstreemz`, `contactflowcrm`, `real-estate`, `people-pipeline` |

## Update Pattern

```sql
-- Update the reference row (transaction_type = 'adjustment')
UPDATE money_flow SET 
  anythingllm_workspace_ids = ARRAY['workspace1', 'workspace2', ...]
WHERE category = 'stream_name' AND transaction_type = 'adjustment';
```

## Key Insights

1. **Aspirational workspace names don't exist** — Old mappings referenced `ai-appliance`, `coaching`, `ai-appliance-customers`, `dealsdesk-sourcing-intel`, `content`, `content-planning`, `affiliate`, `seo-optimization` — none exist in the actual 15 workspaces.

2. **Agent names ≠ Workspace slugs** — `social-media-manager` and `monetization-manager` are conceptual owning agents, not actual AnythingLLM workspaces or Hermes profiles.

3. **Mapping is many-to-many** — One workspace (e.g., `dealsdesk`, `agent-ecosystem`, `content-seo`, `infrastructure-nodes`) serves multiple streams. This is correct — infrastructure/workspaces are shared.

4. **Oliabo spans 3 workspaces** — `oliabo-campaign`, `oliabo-lead-gen`, `oliabo-monolith` all map to `affiliate_sales` (Oliabo is an affiliate program).

5. **CryptoStreemz + TrafficStreemz → affiliate_sales** — Both are MLM-style platforms with commission structures.

## Verification Query

```sql
SELECT category as stream, anythingllm_workspace_ids 
FROM money_flow 
WHERE transaction_type = 'adjustment'
ORDER BY category;
```