# AnythingLLM Conflict Audit — 2026-09-17 06:00 CDT

## Summary
5 NEW conflicts found. 5 queued for Brian in ecosystem_central.public.questions (IDs 538-542).

## New Conflicts Found

| # | File | Conflict | Priority |
|---|------|----------|----------|
| 1 | ECOSYSTEM_ARCHITECTURE.md | 55 A2A agents listed vs 7 reality; all comms A2A vs knowledge_bridge; 3 nodes vs 76 graph nodes | **high** |
| 2 | ECOSYSTEM_ARCHITECTURE.md | AMD 7002P Server in hardware roadmap — deprecated per Sep 14 notes | medium |
| 3 | ECOSYSTEM_ARCHITECTURE.md | Node Zero Redis (port 6379) — unverified/deprecated | medium |
| 4 | ECOSYSTEM_ARCHITECTURE.md | Monthly QLoRA Gemma 4 12B retraining — retired Jul 2026 | medium |
| 5 | server-buying-strategy-2026-09-11 | R720XD $149 lot — R730 is current floor, purchase risk | **high** |

## Previously Queued (already in questions table)
- daily-distill-2026-08-17 R720XD references: 4 entries (IDs 465, 478, 479, 487, 488, 489, 508, 527 from Sep 1-16)
- July sync file audits: DDR3 server questions in 2026-07-05 through 2026-07-11 ecosystem-knowledge-sync files
- July 11/14 conflict audits: 5+4 conflicts queued

## Method
1. grep for R720|DDR3 server|gamma-pipeline|mechanical-dream|A2A-only|no-PostgreSQL|AMD-7002P across custom-documents JSON + hotdir workspace md files
2. Cross-referenced against SOUL.md 24h learnings, tailscale node list, and existing questions table
3. Filtered out already-queued conflicts (4+ entries for daily-distill-2026-08-17 R720XD)
4. Verified current reality: 7 Hermes agents, knowledge_bridge active (291 entries/7d), 76 graph nodes, R730 floor

## Key Finding
**ECOSYSTEM_ARCHITECTURE.md is 3 months stale** (last updated Jun 15, 2026). It's the worst single document — contains 4 of the 5 new conflicts. It lives in `/home/successbrian/anything-llm/storage/documents/custom-documents/` and is vectorized in AnythingLLM.

## Schema Notes
- `ecosystem_central.public.questions` columns: id, question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, answered_at, created_at, updated_at, heartbeat_at
- `source_type` CHECK constraint: agent_uncertainty, audience, pressing_issue, ecosystem_curiosity, brian, gemini, task_blocker
- `altair.agent_dreams` columns: agent_name, category, summary, key_findings (text[]), full_log, dream_at
- `altair.second_brain` columns: topic, category, content, confidence, source, verification, tags, expires_at