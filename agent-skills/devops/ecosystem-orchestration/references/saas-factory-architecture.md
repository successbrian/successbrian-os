# SaaS Factory Architecture — Jul 29, 2026

Built during the Jul 28-29 session when Brian asked for "40+ vibe coded websites simultaneously."

## Components

### Queue System
- `/home/successbrian/saas/ideas.jsonl` — one JSON SaaS idea per line
- Format: `{"slug":"app-slug","name":"App Name","pitch":"one-liner","features":["f1","f2"],"price":"$29/mo","stack":"flask+sqlite+stripe","db_tables":["users","items"],"target":"small businesses"}`
- Survives restarts, always persistent
- Add via: `python3 saas_factory.py --idea '{...}'`

### Builder Pipeline
Each app goes through the SBOS Devin pipeline:
1. SPEC.md generated from idea JSON
2. OpenCode runs Plan phase → JSON build plan
3. OpenCode runs Build phase → generates 15+ files per app
4. Test phase → syntax checks + pytest
5. Deploy phase → systemd service suggestion

### Output
- `/home/successbrian/saas/<slug>/` — built app directory
- `saas/built.jsonl` — successful builds with timestamps and file counts
- `saas/failed.jsonl` — failed builds for retry
- SBOS goal created per app for tracking

### Templates
Five pre-built SaaS templates included as starting points:
- MicroCRM — contact + deal + task management
- InvoiceFlow — invoice generation with Stripe
- CodeVault — code snippet storage and sharing
- FormForge — drag-drop form builder
- StockPulse — inventory tracking with alerts

### Model Fallback Chain
Configured in sbos_devin.py:
1. deepseek/deepseek-chat (funded, primary)
2. nvidia/nemotron-3-ultra-550b-a55b:free (550B, best free)
3. cohere/north-mini-code:free (code-specific)
4. openrouter/auto (auto-picks free)

### Scale
- Default: 3 parallel workers
- Scale: `SAAS_FACTORY_WORKERS=10`
- Timestamp: 600s per app (adjustable via `SAAS_BUILD_TIMEOUT`)
- Continuous mode: `python3 saas_factory.py --watch` (processes queue forever, sleeps 30s when empty)

## Integration with SBOS

Each SaaS build:
1. Creates an SBOS goal (source='saas_factory')
2. Goal → orchestrator → project → tasks
3. CrewAI/OpenCode workers claim and execute
4. Progress tracked in goal status
5. Failed builds → goal resilience engine tries different approach
