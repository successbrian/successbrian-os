---
name: second-brain
description: Universal second-brain skill. Before any task, consult altair.second_brain + cross-agent sources. After the task, write back what was learned. Brain grows with every interaction. Never trust training data when the brain has fresh data.
tags: ["knowledge", "memory", "second-brain", "intel", "verify"]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Second Brain — Mandatory Knowledge Workflow

## The Rule (Non-Negotiable)

**Every task** follows: **CONSULT → ACT → WRITE BACK**.

1. **CONSULT** — Query the second brain and every available intel source BEFORE doing any work
2. **ACT** — Execute using fresh intel, not stale training knowledge
3. **WRITE BACK** — After completing the task, write what you learned back into the second brain

**When this skill is loaded, it overrides default behavior.**

---

## Step 1: CONSULT (before doing anything)

For EVERY prompt, run these checks in order:

### 1a. altair.second_brain (the primary source)
```sql
SELECT topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags
FROM altair.second_brain
WHERE expires_at > now()
  AND (topic ILIKE '%{keyword}%' OR tags && ARRAY['{tag1}','{tag2}'])
ORDER BY confirmed_at DESC;
```
> **SCHEMA FIX** (verified 2026-11-27): second_brain and second_brain_active are in `altair.*` schema, not `public.*`. Use `altair.second_brain` and `altair.second_brain_active` for second-brain queries.
- If entries exist: **use them**. If confidence is 'low' or verification is 'inference', flag that to Brian.
- If no entries: proceed to 1b.

### 1b. Cross-check available ecosystem sources
Query based on topic type:
- **Pricing/hardware**: `public.gpu_specs`, `public.motherboard_specs`, `public.ram_needs`, `public.price_history_archive`
- **Pipeline state**: `people_unified.people` (msv_date counts), `ecosystem_central.production_hourly`
- **Recurring verifications**: `public.recheck_registry` (what's due for re-check today)
- **Agent knowledge**: `public.knowledge_bridge` (messages from other agents)
- **Questions from Brian**: `public.question_engine_backup` (unanswered questions — `altair.question_engine` does not exist)
- **Research insights**: `public.research_insights`
- **AnythingLLM**: Query AnythingLLM API for relevant workspace chunks
- **A2A hub**: `http://100.118.196.66:18087/` — poll other agents' inboxes for relevant context

### 1c. Web search (only when ecosystem sources don't cover it)
Use web_search when the topic requires CURRENT external data (market prices, stock info, live events, etc.). **Mark verification='web_search'** in the write-back.

### 1d. Session search (look at past conversations)
Use session_search for context from THIS session. For prior sessions with Brian, check memory/YYYY-MM-DD.md files from recent days.

---

## Step 2: ACT (do the work)

Execute the task using the CONSULTED data. Principles:
- **Use gathered intel directly**. Don't fall back to training data when you have fresh sources.
- **If sources conflict**: pick the most recent, flag the conflict in write-back.
- **If sources are stale (expired)**: flag it to Brian, note what needs verification.
- **Brian-locked rules** take precedence over everything (revenue streams, hardware sizing, etc.)

---

## Step 3: WRITE BACK (after completing the task)

Every completed task yields at least one fact worth saving. Insert into `altair.second_brain`:

```sql
INSERT INTO altair.second_brain
  (topic, category, content, confidence, source, verification, expires_at, tags, session_id)
VALUES
  ('short-label', 'category', 'what was learned', 'high', 'where-it-came-from',
   'direct_query|web_search|brian_confirmed|cross_agent|inference',
   'EXPIRE-DATE', '{array','of','tags}', '<session-id>');
```

### Ticket-closure harvesting (automatic — Brian rule, 2026-09-12)

Closing a ticket in `altair.issues` (status → `resolved`/`closed`/`wont_fix`)
**automatically** writes the learned insight to `altair.second_brain` via trigger
`trg_issue_closure_harvest`. You do NOT need to manually write back after closing
a ticket — but DO put the actual lesson in the ticket's `resolution` field (that's
what gets harvested; an empty resolution yields no lesson). The auto-entry uses
`category='lesson'`, `verification='ticket_resolution'`, `source='ticket:<issue_id>'`,
90-day expiry, and tags `{ticket, lesson, <issue_id>, <priority>}`. One lesson per
ticket (dedup-guarded).

### Expiry rules (CRITICAL)
| Category | Default Expiry | Why |
|----------|---------------|-----|
| **hardware_pricing** | 14 days | Prices change fast |
| **hardware_specs** | 30 days | Specs stable but verify before quoting |
| **pipeline_state** | 7 days | Operational state changes daily |
| **system_state** | 7 days | Services crash, get fixed, change |
| **business_rule** | 90 days | Brian's rules are semi-stable |
| **persona** | 365 days | Stable preferences |
| **vendor** | 30 days | Business relationships shift |
| **infra** | 14 days | Migrations, crashes, config changes |
| **workflow** | 30 days | Procedures evolve |
| **lesson** | 90 days | Lessons persist but verify |
| **general** | 30 days | Default |

**NEVER set expires_at > 90 days without Brian's approval.**

### Content guidelines
- **Be specific**: "HP ProDesk 64GB DDR4" not "some computer"
- **Cite your source**: terminal query result, web URL, Brian's words
- **Note confidence**: high = verified from live data; medium = single source; low = inference/uncertain
- **Include tags**: searchable keywords
- **Mark staleness**: if you're not sure it's current, say so in content + set confidence='low'

---

## Session Open/Close Ritual

### Session OPEN (auto-check at session start)
1. Query `altair.second_brain` for recent entries (filter expires_at > now())
2. Check `public.recheck_registry` for entries due today (if exists — table may be sparse)
3. Check `public.knowledge_bridge` for messages from other agents
4. Check `public.question_engine_backup` for unanswered Brian questions
5. Note what needs re-verification, then proceed

### Session CLOSE (auto-check at session end)
1. Write a dream to `public.agent_dreams` (what was done, what was learned)
2. Broadcast learnings to `public.knowledge_bridge` with `target='all'`
3. Ensure at least one write-back to `altair.second_brain` happened during the session
4. Flag items needing Brian's decision

---

## Anti-patterns (Do NOT do these)

1. **DO NOT** skip the CONSULT step because "I know this already" — the brain knows better than training
2. **DO NOT** write stale training data as facts — if you can't verify it from a live source, mark it as inference
3. **DO NOT** set expires_at far in the future without Brian's approval
4. **DO NOT** skip write-back because "it was a small thing" — every fact counts
5. **DO NOT** DELETE stale entries — mark them expired (set expires_at to now()) and let Brian decide
6. **DO NOT** trust agent dreams/knowledge_bridge as ground truth without verification — consult second_brain for the verified version

---

## Integration with Other Skills/Practices

- **infrastructure-triage**: Consult second_brain for infra history before diagnosing
- **enrichment-pipeline-diagnostics**: Consult second_brain for pipeline state before assessing
- **hardware-scoring**: Consult second_brain for pricing/specs before scoring
- **dealsdesk-ecosystem**: Consult second_brain for pricing rules and grading criteria
- **daily self-improvement**: Every daily improvement is a second_brain write-back

---

## Enforcement

This skill is loaded on every altair session. If you catch yourself about to answer from training data without checking second_brain first, STOP and consult first. Brian's second brain is the source of truth, not your model weights.
