# SBOS Blog Module Integration - Sep 2026

## Overview
Each user of successbrian-os must prompt their agent to build a unique blogging module. The shared content engine (blog_manager, blog_ideation.py) stays separate.

## Tables Created

### successbrian_os.blog_state
- Synced from public.goals (blog/content/seo goals)
- 76 rows (as of Sep 20 2026)
- Columns: id, initiative_id, goal_id, blog_id (UNIQUE), blog_name, blog_platform, status, published_count, draft_count, last_publish_date, revenue_monthly, blockages, last_updated, last_updated_by, assigned_worker, priority, notes
- Status mapping: goals cancelled→completed, active/pending→active, blocked→blocked

### successbrian_os.blog_module_contracts
- Per-user module ownership contracts
- 3 rows (altair, content, lyra)
- Columns: id, user_agent, module_name, module_type, ownership_type, state (JSONB), verification_status, verification_notes, parent_module_id, created_at, updated_at
- UNIQUE(user_agent, module_name)
- Typical: altair=mixed/private (70 blogs), content=mixed/shared (5 blogs), lyra=newsletter/delegated (1 blog)

### successbrian_os.user_blog_modules
- Agent integration prompts
- 3 rows (one per user)
- Columns: id, user_agent, module_id, sbos_blog_id, role ('owner'), prompt_template, last_prompted_at, build_status ('not_started'), build_notes, created_at, updated_at
- UNIQUE(user_agent, module_id)
- FKs: module_id → blog_module_contracts.id, sbos_blog_id → blog_state.blog_id

### successbrian_os.logs
- Execution audit log (NOT file-based)
- Columns: id, source_agent, log_level, component, message, details (JSONB), hostname, created_at

## Views
- successbrian_os.agent_workload - Per-worker blog counts
- successbrian_os.priority_actions - Blog actions sorted by urgency
- successbrian_os.blog_dashboard - Full join dashboard

## Verification Script Pattern
Use ad-hoc verification with hermes-verify prefix:
```python
#!/usr/bin/env python3
"""Ad-hoc verification: sbos_blog_module_sync.py"""
import sys, os, subprocess
sys.path.insert(0, '/home/successbrian/scripts')
import psycopg2, ast
# ... verification checks ...
```

## Critical Schema Notes
- public.second_brain in ecosystem_central HAS updated_at column
- public.second_brain in altair does NOT have updated_at column
- Always write to ecosystem_central.public.second_brain
- Use parameterized SQL with proper types (JSONB, arrays, timedelta)
- PostgreSQL does NOT support text[:100] subscripting - use left(content, 100) or Python slicing
- Escape $ in psql via terminal(): use \\$0 or single quotes