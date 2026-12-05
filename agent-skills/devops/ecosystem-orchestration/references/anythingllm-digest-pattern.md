# AnythingLLM Workspace Digestion Pattern

A systematic approach for discovering knowledge gaps and system state through document analysis.

## When to Use

- Weekly knowledge base audits
- Pre-strategic planning sessions  
- Understanding ecosystem architecture
- Identifying stalled pipelines and gaps
- Generating questions for Brian/Gemini

## Priority Order

Process documents in this sequence (spread across multiple sessions):

1. **successbrian-ecosystem workspace** — ecosystem bible, manifest, architecture
2. **mavity-ecosystem-operations-manual.md** — core operational procedures
3. **custom-documents** — contactflowcrm, mavity, agent architecture
4. **custom-documents** — texit, doughdiamonds, projects
5. **custom-documents** — intel dossiers, research files
6. **Session logs, dreams, historical records**

## Session Workflow

### 1. Document Discovery
```bash
# Find all documents
find /home/successbrian/anything-llm/storage/documents -type f \( -name "*.md" -o -name "*.txt" -o -name "*.json" \)
```

### 2. Focused Batch Reading
Read 3-5 documents per session. Don't try to consume everything at once.

### 3. Key Observations Extraction
For each document, capture:
- Projects mentioned (with owner, status, blockers)
- Agents referenced (should exist? stalled? needing fire-up?)
- Infrastructure patterns (databases, pipelines, integrations)
- Strategy insights (revenue streams, coordination rules)
- Technical details (hardware, configurations, paths)

### 4. Gap Identification
Look for:
- Missing agents (referenced but no profile exists)
- Stalled pipelines (cron jobs failing, daemons dead)
- Data disconnects (bridge reads different table than writer)
- Coordination gaps (MLM conflicts, duplicate outreach risk)
- Knowledge gaps (prices needed, questions to research)

### 5. Questions for Brian
Write 3-5 specific questions at the end of the digest. Format:
```
## Questions for Brian

1. [Specific question about pricing/research needed]
2. [Workflow clarification]
3. [Decision needed on X]
4. [Feedback on Y pipeline]
5. [Z coordination issue]
```

### 6. Output Location
Write digest to: `/home/successbrian/memory/anythingllm-digest-$(date +%Y-%m-%d).md`

## Common Patterns Discovered

### Data Disconnects
Often the bridge reads from `table_A` while collector writes to `table_B`. Always verify:
```sql
-- Check both tables for existence
SELECT COUNT(*) FROM table_A WHERE status='bridged';
SELECT COUNT(*) FROM table_B WHERE status='processed';
```

### Pipeline Bottlenecks
Look for:
- 974K tasks in `msv_lookup` → processor daemon died
- Tasks stuck in `pending` → no downstream processor
- `next_run` dates in past → cron scheduler blocked

### Intentional Backlog Pattern
Sometimes stagnant counts aren't problems — they're intentional backlogs waiting for the right moment to process (e.g., msv_lookup clearing when msv_enrich is inactive).

### Legacy Path Obsolescence
Files move. Scripts reference old paths. Verify with:
```bash
grep -r "old-script-path" /home/successbrian/.hermes/profiles/
```

## System Health Cross-Check

Always run these after digest:
```bash
# Load average (hardware stress)
uptime

# Memory pressure  
free -h

# Disk space
df -h /home/successbrian

# Key daemon status
ps aux | grep -E "qwen_task_daemon|searxng_processor|instagram" | grep -v grep
```