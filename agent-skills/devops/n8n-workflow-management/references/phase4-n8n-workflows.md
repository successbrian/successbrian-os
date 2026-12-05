# Phase 4 n8n Workflow Consolidation (Sep 14 2026)

## Shared n8n Workflows Across 4 Initiatives

### 1. Spec Generator Workflow (Content 24 + Vibe 28)
**Goal 1674 (Content) + Goal 1674 (Vibe) — IDENTICAL REQUIREMENT**

**Input:** `blog_manager.ideas` (cluster_id, target_keyword, category, affiliate_programs, revenue_target)
**Output:** JSON spec for vibe coder agent
```json
{
  "template": "blog|landing|funnel|docs|dashboard",
  "cluster_id": 42,
  "seo_keywords": ["ddr3 inference", "epyc build", "gpu benchmark"],
  "affiliate_programs": ["systeme.io", "gotbackup", "surfshark"],
  "revenue_target": 5000,
  "content_structure": {
    "sections": ["intro", "benchmarks", "comparison", "pricing", "conclusion"],
    "cta_placement": "end_of_section_2"
  },
  "deployment": {
    "target": "cloudflare_pages",
    "domain": "blog-42.brianlathe.com",
    "analytics": ["money_flow", "lead_tracking", "blog_monetization"]
  }
}
```

**n8n Workflow Nodes:**
1. **Cron Trigger** — Daily 06:00 (Content) + On-demand (Vibe)
2. **PostgreSQL Node** — Query `blog_manager.ideas` where status='ready_for_spec'
3. **Function Node** — Transform to JSON spec (above schema)
4. **HTTP Request Node** — POST to vibe coder agent webhook (port 9100)
5. **PostgreSQL Node** — Update `blog_manager.ideas` status='spec_generated'

**Single workflow deployed, both goals reference it.**

---

### 2. CRM Webhook Router (Revenue 23 + Content 24 + Affiliate 26 + Vibe 28)

**Single n8n Workflow** — Routes all inbound webhooks by `source` tag:

```json
{
  "webhook_path": "crm/route",
  "routing_logic": {
    "source:oliabo": {
      "systeme_io": {"tags": ["source:oliabo", "topic:{{topic}}"], "automation": "oliabo-welcome"},
      "clientforce": {"pipeline": "new_lead", "stage": "contacted"}
    },
    "source:blog": {
      "systeme_io": {"tags": ["source:blog", "topic:{{topic}}"], "automation": "blog-nurture"},
      "clientforce": {"pipeline": "blog_leads", "stage": "nurture"}
    },
    "source:affiliate": {
      "systeme_io": {"tags": ["source:affiliate", "launch:{{launch_id}}"], "automation": "launch-jacking"},
      "clientforce": {"pipeline": "affiliate_leads", "stage": "qualified"}
    },
    "source:vibe": {
      "systeme_io": {"tags": ["source:vibe", "site:{{site_id}}"], "automation": "vibe-nurture"},
      "clientforce": {"pipeline": "vibe_sites", "stage": "lead_capture"}
    }
  }
}
```

**n8n Workflow Nodes:**
1. **Webhook Node** — Path: `/webhook/crm/route`
2. **Switch Node** — Route by `source` field in JSON body
3. **4 Branches** — Each calls Systeme.io API + ClientForce API via HTTP Request nodes
4. **Merge Node** — Combine responses
5. **Set Node** — Standardize output format
6. **Respond to Webhook** — Return `{success: true, systeme_io_contact_id: ..., clientforce_lead_id: ...}`

---

### 3. Analytics Ingestion (Port 8090 → 3 Tables)

**Single HTTP Endpoint** — POST `/api/event` on port 8090

**Input:**
```json
{
  "event_type": "open|click|conversion|pageview|signup",
  "source": "oliabo|blog|affiliate|vibe",
  "campaign_id": "campaign_123",
  "lead_id": 456,
  "metadata": {"url": "...", "referrer": "...", "user_agent": "..."}
}
```

**Single PostgreSQL INSERT with CTEs:**
```sql
WITH mf AS (
  INSERT INTO money_flow (transaction_type, category, amount, description, system, stream_group, affiliate_id, lead_id, conversion_event)
  SELECT 'income', 'tracking', 0, 'event:' || $1.event_type, $1.source, 'tracking', $1.metadata->>'affiliate_id', $1.lead_id, $1.event_type
  WHERE $1.event_type = 'conversion'
  RETURNING id
), lt AS (
  INSERT INTO lead_tracking (lead_id, source, event_type, metadata)
  VALUES ($1.lead_id, $1.source, $1.event_type, $1.metadata)
  RETURNING id
), bm AS (
  INSERT INTO blog_monetization (blog_id, event_type, revenue_attribution, metadata)
  SELECT $1.metadata->>'blog_id', $1.event_type, 
         CASE WHEN $1.event_type = 'conversion' THEN $1.metadata->>'amount' ELSE 0 END,
         $1.metadata
  WHERE $1.source = 'blog'
  RETURNING id
SELECT mf.id, lt.id, bm.id;
```

**n8n Workflow:**
1. **Webhook Node** — Path: `/api/event`
2. **Function Node** — Validate payload, enrich with defaults
3. **PostgreSQL Node** — Execute CTE INSERT above
4. **Respond to Webhook** — Return `{money_flow_id: ..., lead_tracking_id: ..., blog_monetization_id: ...}`

---

## Phase 4 n8n Goals with Workflow Requirements

| Goal | Initiative | Workflow Needed | Shared? |
|------|------------|-----------------|---------|
| 1639 | 23 | Oliabo→Systeme.io | CRM Router |
| 1640 | 23 | Oliabo→ClientForce | CRM Router |
| 1645 | 23 | Launch Jacking Engine | Standalone |
| 1674 | 24 | Spec Generator | **Shared with 1674 (Vibe)** |
| 1674 | 28 | Spec Generator | **Shared with 1674 (Content)** |
| 1665 | 26 | Launch Jacking Engine | Shared with 1645 |
| 1674 | 28 | Spec Generator | **Shared** |

---

## Consolidation Actions

### Before Building Any New Workflow
```bash
# Check if identical workflow already exists
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT name FROM workflow_entity WHERE name LIKE \"%spec%generator%\";"'
```

### Deploy Shared Workflow Once
```bash
# 1. Create workflow JSON (spec generator)
# 2. Insert into Node Zero SQLite (3 tables)
# 3. Activate via API
# 4. Both goals reference same workflow ID
```

### Verify No Duplicate Workflows
```sql
-- Check for duplicate names
SELECT name, COUNT(*) FROM workflow_entity GROUP BY name HAVING COUNT(*) > 1;
```

---

## References
- `references/phase4-consolidation-patterns.md` (initiative-goal-management skill) — Full consolidation map
- `references/hwq-n8n-boundary.md` — HWQ vs n8n routing decision
- `references/task-routing-boundary.md` — Classification table