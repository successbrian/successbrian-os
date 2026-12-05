# Phase 4 N8N Consolidation Patterns (Sep 14 2026)

## Overview
This session identified significant n8n workflow consolidation opportunities across the 6 Phase 4 initiatives. The n8n workflow layer is shared by 4/6 initiatives.

---

## N8N Workflow Layer Consolidation

### Shared N8N Workflows Across Initiatives
| Initiative | N8N Workflows Needed |
|------------|---------------------|
| Revenue (23) | Oliabo → Systeme.io, Oliabo → ClientForce |
| Content (24) | Spec generator (blog_manager.ideas → JSON) |
| Affiliate (26) | Launch jacking engine (landing + email + tracker + bonus + dashboard) |
| Vibe Coding (28) | Spec generator (same as Content!) |

**Consolidation:** Single **n8n-builder worker** + shared workflow library. The "spec generator" for Content and Vibe Coding is identical — reads `blog_manager.ideas`, outputs JSON spec.

---

### Quick Wins Implemented

1. **Spec Generator n8n Workflow** — Content (Goal 1674) + Vibe (Goal 1674) share ONE workflow
   - Reads `blog_manager.ideas` → outputs JSON spec for vibe coder
   - Single n8n-builder task instead of duplicate

2. **CRM Webhook Router** — Single handler for Systeme.io + ClientForce
   - Routes by `source` tag: `oliabo`, `blog`, `affiliate`, `vibe`
   - Shared contact schema with tags: `source:oliabo`, `topic:prima`, `campaign:welcome`

3. **Analytics Ingestion** — Port 8090 → CTE writes to all 3 tracking tables
   - Single endpoint: `POST /api/event` → writes to `money_flow` + `lead_tracking` + `blog_monetization`
   - Unified dashboard view

4. **Content Factory Parameterization** — One writer worker, multiple outputs
   - Parameterized by: `content_type` (email/blog/video/social/landing_page), `campaign` (oliabo/gotbackup/affiliate/vibe)

---

## N8N Workflow Deployment Patterns (Phase 4)

### Spec Generator Workflow (Shared Content + Vibe)
```json
{
  "name": "Spec Generator: blog_manager.ideas → JSON Spec",
  "nodes": [
    {"type": "n8n-nodes-base.postgres", "operation": "select", "query": "SELECT * FROM blog_manager.ideas WHERE status='pending'"},
    {"type": "n8n-nodes-base.function", "name": "Build Spec", "code": "return items.map(item => ({json: {topic: item.json.title, seo_phrases: item.json.seo_phrases, target_audience: item.json.target_audience, monetization: item.json.affiliate_programs, template: 'vibe-' + item.json.category}}))"},
    {"type": "n8n-nodes-base.webhook", "name": "Spec Output", "path": "spec/generator"}
  ]
}
```

### CRM Webhook Router (Shared Revenue + Content + Affiliate + Vibe)
```json
{
  "name": "CRM Webhook Router",
  "nodes": [
    {"type": "n8n-nodes-base.webhook", "path": "crm/lead"},
    {"type": "n8n-nodes-base.switch", "rules": {"source": ["oliabo", "blog", "affiliate", "vibe"]}},
    {"type": "n8n-nodes-base.httpRequest", "name": "Systeme.io", "url": "https://api.systeme.io/v2/contacts", "method": "POST"},
    {"type": "n8n-nodes-base.httpRequest", "name": "ClientForce", "url": "https://api.clientforce.ai/leads", "method": "POST"}
  ]
}
```

---

## N8N Node Zero Production Notes

### Verified Runtime (Sep 2026)
- **Node Zero**: `srv1485029` (Hostinger VPS), `100.118.196.66`
- **n8n**: Bare-metal systemd service (`n8n.service`), SQLite at `/root/.n8n/database.sqlite`
- **NOT Docker/Postgres** — historical docs (`n8n-fresno-aug2026-state.md`, `docker-postgres-n8n.md`) are ARCHIVED
- **16 workflows total** (11 active, 5 inactive) — MSV Queue Manager, Oliabo WF1, CRM, Penny, Crypto, YouTube

### SQLite Backup (CRITICAL)
```bash
# NEVER file-copy while n8n running in WAL mode
sqlite3 /root/.n8n/database.sqlite "VACUUM INTO '/path/to/backup.sqlite'"
```

### Webhook Registration Requires 3 Tables
1. `workflow_entity` — main workflow
2. `workflow_history` — version history (required for activeVersionId)
3. `shared_workflow` — project/role mapping (required for activation, role=`workflow:owner`)

**Missing `shared_workflow` = most common cause of 404s after DB insert**

---

## Consolidation Tasks in SBOS

### Goal 1674 (Content): Spec Generator n8n Workflow
### Goal 1674 (Vibe): Spec Generator n8n Workflow  
→ **SAME WORKFLOW** — Content and Vibe both reference this single workflow

### Goal 1639 (Revenue): Oliabo → Systeme.io Webhook
### Goal 1640 (Revenue): Oliabo → ClientForce Webhook
→ Part of CRM Webhook Router (single handler)

### Goal 1665 (Affiliate): Launch Jacking Automation Engine
→ Separate n8n workflow

### Goal 1674 (Vibe): Spec Generator n8n Workflow  
→ Shared with Content Goal 1674

---

## Worker Type: n8n-builder
Must match `delegation_worker_types` exactly:
```sql
SELECT worker_type FROM public.delegation_worker_types WHERE worker_type = 'n8n-builder';
-- altair, analyst, dealsdesk, dealsdesk-vision, decision-gate, developer,
-- enrichment-orchestrator, fixer, graph-architect, monitor, n8n-builder,
-- oliabo-lead, orchestrator, revenue-scanner, scout, writer
```

---

## Related Files
- `references/phase4-consolidation-patterns.md` — Cross-initiative consolidation map
- `references/phase4-deployment-patterns.md` — Phase 4 deployment SQL patterns
- `references/hwq-n8n-boundary.md` — HWQ (Init 14) vs n8n (Init 16) task routing
- `references/phase4-n8n-workflows.md` — N8N Automations initiative (ID 16) 10 goals