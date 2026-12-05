# CRM Lead to Outreach Sequence — n8n Workflows
## 5-Workflow Chain for FastAPI CRM Integration

### Workflow 1: Lead Capture → Enrichment
- **Trigger:** Webhook `/webhook/lead-new` (from FastAPI `/crm/leads`)
- **Action:** Formats lead payload, hands off to enrichment specialist
- **Status:** Active in n8n DB (82.29.155.117:5678)

### Workflow 2: Enrichment → Scoring
- **Trigger:** Receives enriched profile data from enrichment pipeline
- **Action:** Applies DealsDesk Buy Score formula
- **Status:** Active in n8n DB

### Workflow 3: Scoring → Outreach Trigger
- **Trigger:** Score evaluation node
- **Action:** If Buy Score passes threshold, triggers outreach via `/webhook/lead-updated` or `/marketing/campaigns`
- **Status:** Active in n8n DB

### Workflow 4: Outreach Execution & Tracking
- **Trigger:** Scheduled cron (daily 9am) or campaign dispatch event
- **Action:** Executes email/WhatsApp outreach, logs to `/crm/touchpoints`
- **Status:** Active in n8n DB

### Workflow 5: Tracking → Conversion
- **Trigger:** Reply detection or link-click webhook
- **Action:** Updates lead pipeline stage in FastAPI (contacted → interested → converted)
- **Status:** Active in n8n DB

### Import Notes
- All 5 workflows imported directly into n8n SQLite DB (v2.x API auth broken)
- Required 3 tables: workflow_entity, workflow_history, shared_workflow
- Webhooks registered after n8n restart
- Test webhooks at `/webhook-test/<path>`, production at `/webhook/<path>`