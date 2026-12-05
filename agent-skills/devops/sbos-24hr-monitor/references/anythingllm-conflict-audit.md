# AnythingLLM Conflict Audit Pattern

**Source Session:** 6am AnythingLLM Conflict Audit — 2026-08-29
**Agent:** altair
**Category:** Monitoring / Architecture drift detection

---

## Pattern Summary

The AnythingLLM collector's hotdir workspace-files accumulate daily distill and knowledge-sync markdown files. Over time, these files diverge from live system state (PostgreSQL, A2A hub, active profiles). This pattern detects and queues those conflicts for resolution.

**Conflict Classes Detected:**
1. **Data integrity** — claims of missing DBs that now exist (leads_db)
2. **Hardware obsolescence** — retired server parts still referenced as "LIVE" (R720xd, DL360 G9)
3. **Agent identity drift** — stale agent names (enrichment-specialist → vera)
4. **Incomplete artifacts** — stub files with headers but no content

---

## Implementation

### Search Patterns (grep queries)

```bash
# Hardware obsolescence
grep -rn 'R720\|DDR3 server\|gamma-pipeline\|R720xd\|DL360 G9\|FC630' /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md"

# Database existence claims
grep -rn 'leads_db database DOES NOT EXIST\|leads_db.*missing\|leads_db.*not exist' /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md"

# Stale agent names
grep -rn 'enrichment-specialist' /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md"

# Architecture claims
grep -rn 'A2A only\|no PostgreSQL\|mechanical dream' /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md"
```

### Verification Sources (Ground Truth)

| Claim | Verification Query |
|-------|-------------------|
| leads_db exists | `psql -h /var/run/postgresql -U successbrian -d leads_db -c 'SELECT 1'` |
| Active agents | `curl -s -X POST 'http://100.118.196.66:18087/' -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'` |
| Hardware floor | `lshw -short \| grep -i R730` + SOUL.md + MEMORY.md |
| Enrichment agent | A2A hub shows `vera` role=enricher, no `enrichment-specialist` |

### Conflict Resolution Flow

```
1. Scan hotdir .md files for outdated patterns (grep)
2. For each match, query live ground truth (PostgreSQL, A2A, SOUL.md)
3. Classify conflict: HIGH (data integrity), NOTE (documentation drift)
4. INSERT into altair.question_engine (target=brian, category, priority)
5. INSERT into altair.discrepancies (source_a=file, source_b=live, severity)
6. INSERT into altair.agent_dreams (category=6am-anythingllm-audit, summary, key_findings)
7. A2A message/send to meghan-alpha with status
```

### Database Tables Used

- `altair.question_engine` — questions for Brian decision
- `altair.discrepancies` — documented conflicts with source A vs B
- `altair.agent_dreams` — audit log with full context

---

## Example Output (2026-08-29 Audit)

| Conflict | Severity | Files | Resolution Queued |
|----------|----------|-------|-------------------|
| leads_db DOES NOT EXIST | HIGH | daily-distill-08-17, ecosystem-knowledge-08-18 | Update to reflect PostgreSQL leads_db |
| R720 parts STILL LIVE | NOTE | daily-distill-08-17 | Mark R720 retired, R730 floor |
| enrichment-specialist active | NOTE | 15+ files (Aug 7-28) | Replace with vera + knowledge_bridge |
| 2026-08-29 sync is stub | NOTE | 2026-08-29-ecosystem-knowledge-sync.md | Backfill with live state |

**Results:** 4 questions (IDs 191-194), 4 discrepancies (IDs 4-7), 1 dream (ID 2039), A2A sent.

---

## Automation Opportunity

**Next dream focus:** Recurring cron comparing anything-llm hotdir .md content against live PostgreSQL state (agent count, leads_db existence, hardware inventory, active profiles).

**Proposed cron:** `0 6 * * *` (daily 6am) running the audit pattern above, auto-creating questions/discrepancies/dream.

---

## Related Skills

- `sbos-24hr-monitor` — parent monitoring pattern
- `hermes-health-check` — standardized ecosystem health checks
- `ecosystem-orchestration` — daily rhythm, knowledge sync
- `ground-truth-verification` — verify external claims against live DB