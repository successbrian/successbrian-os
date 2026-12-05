# AnythingLLM Conflict Audit — Sep 19, 2026

## Results
- **6 files** in hotdir/workspace-files with pattern matches (R720, DDR3 server, gamma-pipeline, mechanical dream, A2A only, no PostgreSQL)
- **1 file** in custom-documents: ECOSYSTEM_ARCHITECTURE.md (3+ patterns)
- **All 22 architecture questions already queued** — no new questions inserted (9 answered, 11 OPEN)
- **11 open questions** avg age 4+ days, zero resolutions

## Key Findings
1. **daily-distill-2026-08-17.md** persists despite 5+ questions since Sep 1. R720xD, "leads_db DOES NOT EXIST", 20+ vera STALE spam entries all still present.
2. **ECOSYSTEM_ARCHITECTURE.md** unchanged since Jun 15 (100 days). 6+ open questions about agent count, Redis, DDR3 hardware, AMD 7002P roadmap, QLoRA training.
3. **Keyword grep gap**: Questions #540 (AMD 7002P) and #541 (QLoRA training) were NOT found by 6-pattern grep. They match no pattern but are equally stale. Cross-check questions table after grep.
4. **Persistence >18 days**: daily-distill-2026-08-17.md first flagged Sep 1, still not cleaned up Sep 19.

## Writes Completed
- public.agent_dreams: 1 entry
- public.second_brain: 1 entry
- public.knowledge_bridge: 2 entries
- SBOS intake: goal#2036, task#15496

## Escalation Status
- 11/21 architecture questions OPEN = 52%
- Oldest open: #478 (created Sep 3), 16 days old

## Technical Notes
- All DB writes used psql on localhost (127.0.0.1) — 100.118.53.47 hostname failed from cron
- Second_brain/knowledge_bridge: verify column names with \d before INSERT (topic not title, source not sender, message not content, verification not verified)
- altair_intake.py must use `python3` prefix, not shell execution.