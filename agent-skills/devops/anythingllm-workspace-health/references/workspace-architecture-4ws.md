# Workspace Architecture: 4-Workspace Paradigm (Aug 23 2026)

**Problem:** 14 workspaces fragmenting vector retrieval, cross-node auth broken (Postgres keys used instead of native Bearer tokens), stale/empty workspaces consuming resources.

**Solution:** Reduce to 4 strict workspaces with clear access boundaries.

## Phase 1: Purge (Immediate)

| Workspace | Status | Action |
|-----------|--------|--------|
| Real Estate, People Pipeline, GotBackup, Content & SEO, Personal Finance | >13 months stale | Archive to cold storage (compressed JSON on K11-Alpha 2TB SSD), delete from AnythingLLM |
| Infrastructure & Nodes, Oliabo Monolith | Empty (0 docs) | Delete |

## Phase 2: The 4-Workspace Model

### Workspace A: `Core_SOP_Library` (Human-Write / Agent-Read)
- **Purpose:** Immutable single source of truth for multi-stack ecosystem (schema maps, workflow logic, agent prompts)
- **Access:** Brian writes via Obsidian sync or manual upload. Agents (OpenClaw, VPS workers) query via API (`KEY_N8N_READ_ONLY`) — strictly forbidden from writing
- **Content:** Current SOPs, agent prompt templates, schema documentation, workflow diagrams

### Workspace B: `Dynamic_Lead_Enrichment` (Agent-Write / Agent-Read)
- **Purpose:** Ephemeral data ingestion for Oliabo, Got Backup, CryptoStreemz targets
- **Access:** VPS agents (n8n) scrape and push here using write keys. Pruned via cron after leads shipped to PostgreSQL `leads_db` to prevent vector bloat
- **Retention:** 24-48 hours max per document

### Workspace C: `Ecosystem_State` (Read-Only Cache)
- **Purpose:** Lagging reflection of PostgreSQL (ecosystem_central, agent_dreams, inv_builds)
- **Access:** Human/Project Supervisor natural-language queries. NOT for agent decision-making
- **Sync:** CDC pipeline (PostgreSQL WAL → AnythingLLM SQLite) — target <5 min latency

### Workspace D: `DealsDesk_Quarantine` (Sandbox)
- **Purpose:** Total isolation of hardware/pricing re-ingestion loop
- **Access:** Collector writes here. Dedup guard active. Pricing journals, DL360 specs, auction logs
- **Critical:** Walls off "R720 flip target" data so it never bleeds into `Core_SOP_Library` and triggers DDR3 provisioning

## Auth Fix (Node-Zero → K11-Alpha)

Generate native AnythingLLM Bearer tokens in UI (Settings > API Keys):
- `KEY_N8N_READ_ONLY` — Scope: Read (for n8n workflows querying Core_SOP_Library)
- `KEY_MAVITY_WRITE` — Scope: Read/Write (for Mavity agents pushing to Dynamic_Lead_Enrichment)

Inject into n8n credential vault and agent `.env` files on VPS. All Tailscale traffic uses:
```
Authorization: Bearer *** 
http://100.118.53.47:3001/api/v1/workspace/{slug}/chat
```

## Implementation Checklist

- [ ] Generate API keys in AnythingLLM UI
- [ ] Archive 5 stale workspaces (export JSON → K11-Alpha SSD)
- [ ] Delete 2 empty workspaces
- [ ] Create 4 new workspaces with correct slugs
- [ ] Migrate docs: SOPs → Core_SOP_Library, pricing → DealsDesk_Quarantine, leads → Dynamic_Lead_Enrichment
- [ ] Update n8n HTTP Request nodes to new endpoints + Bearer tokens
- [ ] Set up cron prune for Dynamic_Lead_Enrichment (24h retention)
- [ ] Build CDC pipeline: PostgreSQL WAL → AnythingLLM SQLite (Ecosystem_State)