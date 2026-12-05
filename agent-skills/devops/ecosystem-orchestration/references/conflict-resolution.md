# AnythingLLM Conflict Resolution Patterns

> Version: 2.0.0 (updated 2026-07-11)

## Execution Pattern (6am Cron Audit)

The ecosystem evolves faster than AnythingLLM archive files update. Run a daily conflict scan:

### 1. Search for Outdated Patterns

```bash
grep -rl "R720\|DDR3 server\|gamma-pipeline\|mechanical dream\|A2A only\|no PostgreSQL" \
  /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md" 2>/dev/null | head -20
```

For each file found, scan the specific pattern hits:

```bash
grep -in "R720\|DDR3\|gamma\|PostgreSQL|knowledge_bridge" "/path/to/file.md" 2>/dev/null | head -10
```

### 2. Categorize Each Hit

| Category | Description | Example | Action |
|----------|-------------|---------|--------|
| **Actionable Conflict** | File describes current architecture inaccurately | `memory/2026-04-25.md` says "No PostgreSQL on Node Zero" — we now run PG everywhere | Queue for Brian |
| **Historical Record** | Ecosystem sync log file from prior date — naturally stale by design | `2026-07-05-ecosystem-knowledge-sync.md` mentions DDR3 question from that day | Leave as-is (log artifact) |
| **Duplicate Pattern** | Same stale pattern repeated across multiple daily sync files | Same DDR3 eBay question in July 5, 7, 8, 10 sync files | Queue only ONE representative entry; annotate duplicates |
| **Valid Reference** | Analysis doc that's still accurate despite containing an outdated keyword | `2026-06-04-fleet-deal-rules.md` DDR3 pricing analysis is still correct reference material | Keep — mark as KEPT in report |
| **Theoretical Template** | Generic analysis document, not describing actual system | `analysis/propose_capacity_adjustment.md` mentions 5 agents (theoretical scenario) | Queue for Brian to decide if it belongs in workspace |

### 3. Current Reality Reference (July 2026)

Update these as the ecosystem evolves:

**Hardware:**
- DDR3: Rejected for 24/7 inference. Mini PC fleet (DDR5 K11s, DDR4 Foxtrots) is standard
- R720: Killed. R730 is the floor for DDR4
- Storage: Everything → PostgreSQL on K11-Alpha. No .log/.md for system data
- New hardware: ACEMAGIC F5A, GMKtec M6 Ultra, EVO-X2 (future training)

**Agent Architecture:**
- 7 Hermes profiles (altair, meghan-alpha, oliabo-lead, vera, dealsdesk, blog-specialist, seo-specialist) + Gamma 25-worker army
- Communication: knowledge_bridge (95%) + A2A hub (5%)
- All agents use PostgreSQL: leads_db, llm_trainer, ecosystem_central
- No Gamma/Mavity/Redis queue for agent messaging

### 4. Queue Conflicts for Review

Insert ONLY one entry per unique conflict (not one per file — avoid duplicates):

```sql
INSERT INTO ecosystem_central.public.questions
  (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
  ('[filename.md] says [old info]. Our system now [new reality]. Should I update or delete?',
   'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open',
   CASE 'medium' WHEN 'low' THEN 30 WHEN 'medium' THEN 50 WHEN 'high' THEN 70 ELSE 50 END,
   to_jsonb('{"category": "maintenance", "priority_level": "medium", "target_agent": "brian", "context_note": "AnythingLLM conflict audit"}'::text),
   now(), now(), now());
```

For "definitely stale" items you're confident about (e.g., old eBay questions that are no longer relevant), also add a recommendation inline: "Recommended: DELETE — this was resolved when we pivoted to mini PC fleet."

### 5. Write Dream Report

After queueing, write the audit as a dream file:

```bash
cat > /home/successbrian/anything-llm/collector/hotdir/workspace-files/altair-dreams/YYYY-MM-DD-anythingllm-conflict-audit.md << 'DREAM'
# AnythingLLM Conflict Audit — YYYY-MM-DD 06:00 CDT

## Summary
X files flagged. Y conflicts queued for Brian in question_engine (altair schema).

## Files Flagged
| File | Pattern Hit | Verdict |
|------|-------------|---------|
| file.md | Pattern | ❌ Stale / 📋 Historical / 📋 Valid Reference |
...

## Current Reality
- [Hardware]: ...
- [Agents]: ...
- [Database]: ...

## Queued in question_engine
- N entries, category 'maintenance', priority 'low/medium', target 'brian'
DREAM
```

## Outdated Architecture Patterns (July 2026)

### Hardware Strategy Conflicts
| Outdated Reference | Current Reality | Action |
|-------------------|-----------------|--------|
| DDR3 servers for 24/7 operation | Mini PC fleet (ACEMAGIC, TinyMiniMicro) is standard | Archive/update files |
| R720/R730xd as preferred server | R730 is floor (DDR4), but mini PC preferred for inference | Archive/update files |
| Enterprise DDR3 value plays | DDR4/DDR5 or mini PC for inference, R730 for DB | Archive/update files |

### Agent Architecture Conflicts
| Outdated Reference | Current Reality | Action |
|-------------------|-----------------|--------|
| meghan-gamma / Node Gamma | 7 Hermes agents on A2A hub | Archive/update files |
| Mavity/Redis queues | A2A hub (port 18087) + PostgreSQL | Archive/update files |
| A2A-only messaging | Multi-layer: knowledge_bridge (95%) + A2A (5%) | Archive/update files |
| Single agent operation | Multi-agent coordination via subscriptions | Archive/update files |
| 14-15 agents on Gamma | 7 Hermes profiles + 25 Gamma workers (split architecture) | Annotate archival files |

### Database Conflicts
| Outdated Reference | Current Reality | Action |
|-------------------|-----------------|--------|
| "No PostgreSQL running on Node Zero/Gamma" (Apr 2025) | All agents use PostgreSQL on K11-Alpha | Delete or mark as historical |
| .log/.md file logging | PostgreSQL everywhere | Scan for orphaned logging scripts |

### Detection Commands

```bash
# Find outdated patterns in AnythingLLM workspace
grep -rl "DDR3\\|R720\\|gamma-pipeline\\|mechanical dream\\|no PostgreSQL" \
  /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include="*.md" 2>/dev/null

# Check postgreSQL status on all agents
psql -h /var/run/postgresql -U successbrian -d llm_trainer -c "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('altair','people','public');"

# Count workspace files by age
ls -lt /home/successbrian/anything-llm/collector/hotdir/workspace-files/*.md | head -30
```

## Queueing Conflicts for Review

```sql
INSERT INTO ecosystem_central.public.questions
  (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
  ('[Specific conflict description with recommendation]', 'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open',
   50, to_jsonb('{"category": "maintenance", "priority_level": "medium", "target_agent": "brian", "context_note": "Conflict resolution"}'::text),
   now(), now(), now());
```

## Priority Levels
- **high**: Core architecture documents (MAVITY.md, HEARTBEAT.md, gamma_setup_brief.md)
- **medium**: Open questions in ecosystem-knowledge-sync files
- **low**: Memory files with historical references