# R1 Training Question Generation Pattern

Method for generating quality questions for R1-70B training data from cross-source analysis.

## Trigger

When building training data for R1, or when the user asks to generate questions about ecosystem gaps.

## Focus Rotation Areas

Rotate through 5 zones per batch (hourly/daily cron or manual run):

| Area | Sources | What to Look For |
|------|---------|------------------|
| Lead Pipeline | `oliabo_leads`, `leads_enriched`, `enrichment_queue`, `people_pool` | Empty queues with data backlog, processing stalls, source attribution missing |
| Agent Conversations | Hermes sessions (`state.db`), OpenClaw trajectories (`*.jsonl`, `*.trajectory.jsonl`) | Low extraction yields, session patterns, tool-use effectiveness |
| AnythingLLM Knowledge | `anythingllm/custom-documents`, `ecosystem_knowledge` table | Disorganized docs, stale entries, version sprawl, missing workspace structure |
| Infrastructure Patterns | Cron jobs, training runs table, hardware inventory, bridge daemons | Service failures, misconfigurations, resource bottlenecks, stale processes |
| Business Strategy | `business_intel`, `muncheye_launches`, `outreach_queue` | Funnel metrics gaps, missed launches, conversion tracking, ROI data |

## Question Format Rules (Critical)

Each question must:

1. **Reference specific observed data** — include counts, dates, or states
2. **Ask WHY behind the pattern** — don't just report facts
3. **Be actionable** — should lead to a decision or fix
4. **Avoid duplication** — check `r1_training_questions.md` first
5. **Target a single topic** — multi-part questions dilute training signal

## Question Templates

| Pattern | Template |
|---------|----------|
| Empty queue with data | "Table X has Y records but queue Z is empty — is enrichment paused, or is there a processing bug?" |
| Stale data | "Source says Y but database shows Z — which is correct and when was the last update?" |
| Missing integration | "Systeme.io is paid but has no integration — what API calls should a scout make to add contacts and trigger automations?" |
| Performance gap | "Channel X has Y capacity but only Z% utilization — what's blocking full throughput?" |
| Architecture confusion | "Node A is described as X but appears offline — should we trust this documentation or current state?" |

## Cross-Source Investigation Script

Query multiple sources and look for discrepancies:

```bash
# Lead pipeline health
psql -d leads_db -c "SELECT source, COUNT(*) FROM oliabo_leads GROUP BY source;"
psql -d leads_db -c "SELECT status, COUNT(*) FROM leads_enriched GROUP BY status;"

# Agent session yields  
sqlite3 ~/.hermes/profiles/altair/state.db "SELECT COUNT(*) FROM messages;"
ls ~/.openclaw/agents/*/*.jsonl | wc -l

# Knowledge base audit
ls ~/anything-llm/storage/documents/custom-documents/ | wc -l
psql -d ecosystem_central -c "SELECT COUNT(*) FROM ecosystem_knowledge;"

# Infrastructure check
hermes cron list --all | grep -c 'paused\|failed'
ps aux | grep -c 'training_daemon\|bridge_daemon'
```

## Output

Append to `/home/successbrian/.hermes/profiles/altair/scripts/r1_training_questions.md`:
- 25 questions per batch
- Timestamp header: `## YYYY-MM-DD HH:MM TZ — <Focus Area> (25 New Questions)`
- Number sequentially starting from current highest count + 1

Verify non-duplicated with: `grep -c '^[0-9]\+' r1_training_questions.md`

## Reference

See `r1_training_questions.md` for accumulated question bank (currently 145 questions rotating across all focus areas).