# AnythingLLM as Shared Cortex

AnythingLLM is the ecosystem's collective brain. Every agent reads from it before acting and writes to it after learning.

## Workspaces

| Workspace | Slug | Content |
|-----------|------|---------|
| k11-alpha-workspace | `k11-alpha-workspace` | General ecosystem knowledge |
| successbrian-ecosystem | `successbrian-ecosystem` | Business rules, policies, strategies |
| infrastructure-and-nodes | `infrastructure-and-nodes` | System config, IPs, ports, services |
| oliabo-campaign | `oliabo-campaign` | Oliabo-specific knowledge |
| successbrian-skills | `successbrian-skills` | Agent skills and capabilities |

## API

- **Endpoint:** `http://localhost:3001/api/v1`
- **Auth:** `Authorization: Bearer <key>` (key from ecosystem_knowledge table or .env)
- **Workspace API:** `http://localhost:3001/api/v1/workspace/<slug>`

### Query a workspace

```bash
curl -s -H "Authorization: Bearer <key>" \
  http://localhost:3001/api/v1/workspace/k11-alpha-workspace/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What do we know about X?", "mode": "query"}'
```

## Workflow for All Agents

### Read Protocol (Before Acting)
1. Before executing any task, query AnythingLLM for relevant knowledge
2. Check the appropriate workspace based on task domain
3. If AnythingLLM has relevant knowledge, reference it before acting
4. If AnythingLLM has nothing, proceed and write what you learn

### Write Protocol (After Learning)
1. After completing a task that produced new knowledge, write it to AnythingLLM
2. Format as clean markdown with clear title and date
3. Choose the right workspace for the content
4. Include: what was learned, why it matters, date discovered, source agent

### Maintenance Protocol (Altair as Librarian)
1. Periodically review AnythingLLM knowledge for stale or incorrect entries
2. Flag outdated information to Brian for verification
3. Remove or update confirmed-stale entries
4. Consolidate duplicate information
5. Generate synthetic training pairs from new knowledge for the monthly retraining cycle

### Agent Mindset
- **Always read first** — Don't assume you know the current state
- **Always write after** — If you learned something, share it
- **Always question** — If something looks old or wrong, flag it
- **AnythingLLM is your extended memory** — Use it, contribute to it, trust it
