# Conflict Detection: Outdated Architecture References in AnythingLLM

Detect knowledge base entries that describe obsolete hardware, pipeline names, agent counts, or architecture patterns. This supplements the freshness check (which looks at *when* docs were written) by looking at *what* they say.

## The Current-Reality Checklist

Before scanning, load these facts as the current ecosystem state:

| Domain | Dead / Obsolete | Current Reality |
|--------|----------------|-----------------|
| Hardware | R720 (DDR3 server for 24/7) | R730 is floor. Mini PC fleet (DDR5 K11s, DDR4 Foxtrots) is the standard for always-on compute. |
| Pipeline names | gamma-pipeline, mechanical-dream, Gamma | knowledge_bridge + 7 Hermes profiles. The old names are dead. |
| Agent count | 2 agents, "Gamma agent army" | 7 named Hermes profiles (altair, meghan-alpha, vera, oliabo-edina, lyra, ...) + whatever Gamma workers remain as batch-only. |
| Communication | A2A only | A2A + knowledge_bridge supplement each other. |
| Logging | .log file dumps, .md file dumps | Everything goes to PostgreSQL (`leads_db`, `llm_trainer`, `ecosystem_central`, `anythingllm`). |

## Scan Command — Updated Aug 23 2026

**Scan TWO locations — the hotdir AND the already-ingested `.processed/` workspace directory. Stale documents exist in both.**

```bash
# Phase 1a: scan hotdir workspace-files (exclude housekeeper/ — retired Jul 22, expected stale)
grep -rli "R720\|R710\|DDR3\|DDR2\|gamma.pipeline\|mechanical dream\|housekeeper\|A2A only\|no PostgreSQL\|\.log file" \
  /home/successbrian/anything-llm/collector/hotdir/workspace-files/ \
  --include="*.md" --exclude-dir=housekeeper 2>/dev/null | head -20

# Phase 1b: scan already-ingested .processed/ directory — often richer in stale content
grep -rli "R720\|R710\|DDR3\|DDR2\|gamma.pipeline\|mechanical dream\|A2A only\|no PostgreSQL\|housekeeper\|\.log file" \
  /home/successbrian/anything-llm/workspace/.processed/ \
  --include="*.md" 2>/dev/null | head -20
```

### Compare Against Current Reality

For each match, determine:
1. **What it says** — exact text, line, file
2. **What it should say** — given current reality
3. **Verdict**:
   - ❌ **Stale** — factually wrong. Should be updated or removed.
   - 📋 **Historical** — contextually valid as a snapshot of past state (e.g., "Gamma is offline, migrating"). Keep.
   - ✅ **Cosmetic** — a label that's stagnant but harmless (e.g., "Gamma workers idle" in a heartbeat log). Low priority.
   - ✅ **Not conflict** — the reference is to current architecture (e.g., R730 is mentioned, not R720). Fine.

### 🧠 Knowledge Preservation Principle (Aug 23 2026)

**Preserve all learned knowledge. Only flag/remove when there's a genuine contradiction with new/better information.**

Do NOT delete pricing journals, flip-target research, authorized build specs, or procurement scripts just because they mention "obsolete" hardware. Context determines validity:

| DDR3 Context | Verdict | Action |
|--------------|---------|--------|
| Authorized R720xd batch nodes (budget-constrained) | ✅ Valid learned knowledge | KEEP, tag `budget_authorized` |
| DealsDesk DDR3 pricing for flip targets | ✅ Valid learned knowledge | KEEP, tag `flip_target_pricing` |
| DDR3 procurement scripts for authorized builds | ✅ Valid learned knowledge | KEEP, tag `active_budget_build` |
| Generic "DDR3 viable for AI inference" claims | ❌ Contradicted by new data | UPDATE with qualifier |
| Housekeeper/Gamma pipeline DDR3 references | ❌ Retired architecture | DELETE |

The audit should distinguish **authorized budget builds** vs **stale architectural claims**. Only flag the latter.

### ⚠️ Critical Cross-Reference Rules (Aug 2026)

**Phase 2: Cross-reference EVERY hit against SQLite workspace_documents.**

Many `.processed/` files are NOT tracked in SQLite (orphans) — only SQLite-tracked docs matter.

```bash
# ⚠️ workspace_documents.filename is stored as "<name>-<hash>.json" 
#    (e.g. "ddr3-ecc-reg-pricing.md-42c50bd7...json")
#    NOT the bare .md filename. Always use LIKE '%keyword%', NEVER exact match.

for docname in $(echo "<filename pattern>"); do
  sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db \
    "SELECT docId, workspaceId, json_extract(metadata, '$.title') FROM workspace_documents WHERE filename LIKE '%${docname}%';"
done
```

**Phase 3: For each SQLite-confirmed conflict, get context**
```bash
grep -n -i "<pattern>" "<filepath>" | head -5
```

### 🚨 Re-Ingestion Loop Detection (NEW Aug 19 2026)

**Distinct from orphan crisis and ordinary duplication.** Collector process (`cd collector && node index.js`) writes `raw-` docs with fresh UUID every cycle — no dedup guard.

**Detect via SQLite** (strip trailing UUID suffix with substr since regexp_replace not available):
```bash
sqlite3 -cmd ".timeout 8000" /home/successbrian/anything-llm/server/storage/anythingllm.db \
  "SELECT substr(filename,1,length(filename)-42) AS logical, COUNT(*) FROM workspace_documents WHERE workspaceId=7 AND filename LIKE 'raw-%' GROUP BY logical ORDER BY COUNT(*) DESC;"
```

**Signals:**
- `raw-vendor-contact-unknown` = 26,165 copies (was 1 logical doc)
- `raw-inventory-lot-mixed-lot` = 9,588 copies
- DealsDesk W7 total: 106 → 35,862 docs (330x)
- Collector log shows `-- Working Raw Text doc Vendor Contact - Unknown --` → `[SUCCESS]: Raw text and metadata saved` repeating

**Fix:** Add dedup guard to collector (check workspace_documents before writing), then purge via SQLite.

## Queuing Conflicts for Brian — Dedup FIRST

**⚠️ The audit runs DAILY. Conflicts re-detected every morning pile up as duplicate questions unless you check for existing pending questions.**

```bash
# Check for already-queued conflicts before inserting
psql -h /var/run/postgresql -U successbrian -d llm_trainer -c "
SELECT id, status, priority, left(question,100) FROM altair.question_engine
WHERE question ILIKE '%dl360%' OR question ILIKE '%housekeeper%'
   OR question ILIKE '%ddr3%' OR question ILIKE '%no postgres%'
ORDER BY id DESC LIMIT 10;"
```

Only INSERT when NO existing `pending` question covers that file/cluster. If prior audit already queued it and it's still `pending`, note it in the dream and move on — do NOT re-queue.

`ecosystem_central.public.questions` schema: `id, question_text, source_agent, source_type, confidence_signal, routed_to, status (default 'open'), priority (int 0-100), context (jsonb), answered_at, created_at, updated_at, heartbeat_at`.

```bash
psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "
INSERT INTO ecosystem_central.public.questions
    (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
    ('AnythingLLM file [filename] says [old info]. Our system now [new reality]. Should I update or delete?',
     'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open',
     CASE 'medium' WHEN 'low' THEN 30 WHEN 'medium' THEN 50 WHEN 'high' THEN 70 ELSE 50 END,
     to_jsonb('{\"category\": \"maintenance\", \"priority_level\": \"medium\", \"target_agent\": \"brian\", \"context_note\": \"Conflict resolution\"}'::text),
     now(), now(), now());
"
```

## Writing the Dream — Correct Schema (Aug 2026)

**⚠️ Use actual `altair.agent_dreams` schema — NOT old column names.**

Verify with `\d altair.agent_dreams` before writing. Correct columns:
- `agent_name` (not `agent`)
- `summary` (not `title`/`content`)  
- `full_log` (detailed body)
- `key_findings` is `text[]` (PostgreSQL array)
- `dream_at` auto-defaults `now()` (no `created_at` column)

**Avoid `psql -c` for complex content** — multiline strings with single quotes cause unterminated quoted string errors. Write SQL to a temp file with `write_file`, then `psql -f`:

```sql
-- Write to /tmp/altair-dream.sql, then: psql -h /var/run/postgresql -U successbrian -d llm_trainer -f /tmp/altair-dream.sql
INSERT INTO altair.agent_dreams (agent_name, category, summary, key_findings, full_log)
VALUES (
  'altair',
  'infrastructure',
  'AnythingLLM 6am Conflict Audit — YYYY-MM-DD — X conflicts found, Y queued for Brian.',
  ARRAY[
    'Finding 1: description',
    'Finding 2: description'
  ],
  E'## Full audit log\n\nDetails here...'
);
```

**Use dollar-quotes (`$$...$$`)** for string literals with apostrophes (e.g. `$$Brian's$$`, `$$you own$$`) — eliminates single-quote escaping. Works inside `ARRAY[$$...$$, $$...$$]` for `text[]` columns like `key_findings`.

## Cleaning Up After Resolution

When Brian approves bulk updates:
- For **@brian-tagged questions** about dead hardware: remove the question or rewrite to reference current architecture
- For **stale TCO research**: prune or add a "superseded by mini PC fleet decision" note
- For **cosmetic labels**: bulk sed rename across workspace files
- Never mutate files without first logging the change to the dream audit
