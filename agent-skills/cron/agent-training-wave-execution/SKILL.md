---
name: agent-training-wave-execution
description: "Verify KB and DB state before cron training block execution."
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Agent Training Wave Execution

Class-level workflow for cron-triggered training-wave blocks. Applies to any agent that runs scheduled training phases with knowledge-bridge instructions and DB-backed state.

## When to Use

- Cron prompt references a specific KB message as the "authoritative block map"
- Agent must verify current state before claiming progress
- Public agency/county sites must be queried for live data
- Outputs are dreams + KB asks, not user-facing replies

## Golden Rule

**Verify first, execute second, fabricate never.** If the KB message or state table does not match the cron prompt's claims, flag it as a blocker — do not silently fall back to stale assumptions.

## Execution Sequence

### 1. Verify the KB Block Map

```sql
SELECT id, source_agent, target_agent, LEFT(message, 300) AS snippet, urgency, created_at
FROM knowledge_bridge
WHERE id = <claimed_kb_id>;
```

**Pitfall:** The cron prompt may reference the wrong KB ID. If the returned message is unrelated (e.g., a research request, not a block map), STOP and send a high-urgency KB ask to altair. Do not proceed with execution against a phantom block map.

**Pitfall:** KB message may exist but be stale (e.g., Wave 3 map when Wave 4 is claimed). Compare `created_at` against the wave start time.

**Pitfall:** The KB ID referenced in the cron prompt may be completely unrelated to the wave directive (e.g., a content_opportunity intel dump). If verification shows the KB message is NOT a block map, treat the **cron prompt itself as the authoritative block map** and flag the KB mismatch in your dream. Do not block execution on a phantom KB.

**Pitfall:** KB `urgency` column is constrained to `routine`, `important`, or `critical`. Do not insert `high`, `medium`, or other values — the insert will fail with a check violation.

### 2. Verify State Tables

Query the actual tables the cron prompt claims to track. Never trust prompt-stated counts.

```sql
-- Example pattern
SELECT COUNT(*) FROM public.real_estate_deals;
SELECT COUNT(*) FROM public.real_estate_tax_liens;
SELECT COUNT(*) FROM public.real_estate_buyers;
```

**Pitfall:** Prompts may reference a schema that does not exist (e.g., `llm_trainer.altair`). If schema/table is missing, flag as infrastructure gap — do not substitute alternate tables and claim success.

**Pitfall:** Row counts may be 0 when the prompt claims dozens/hundreds of records. This means the data pipeline is broken, not that the agent should skip verification.

### 3. Execute the Block

Work only the hour-assigned block. Do not execute adjacent hours.

**Public-data curl fallback:** If web_search returns junk/semantic-only results, direct-curl county/agency sites. For MN tax forfeit land:
- Pine County: `pinecountymn.gov/departments/land/tax_forfeited_land_for_sale.php`
- St Louis County: `stlouiscountymn.gov/departments-a-z/land-minerals/`

**Pitfall:** County sites may use JS-rendered content that curl cannot access. If the substantive content is missing after stripping scripts/styles, note it as unverifiable rather than fabricating details.

**Pitfall:** "Registration-free" or "OTC" claims must be verified on the actual county site text. Do not infer process names from URL structures alone.

### 4. Write the Dream

Insert into `lead_scraper.agent_dreams` (or the agent's assigned dreams table):

```sql
INSERT INTO lead_scraper.agent_dreams (agent_name, category, title, content, tags, created_at)
VALUES (
  'real-estate-lead',
  'training_phase2',
  'Phase 2 Wave N Block X — <title> (<hour> CDT <date>)',
  '<full block execution report>',
  ARRAY['training_phase2', 'blockX', '<county>', '<state>', '<topic>'],
  'now()'
) RETURNING id;
```

**Pitfall:** Use the correct schema/table for dreams. Some agents write to `public.agent_dreams`, others to `lead_scraper.agent_dreams`. Verify the table exists before writing.

**Pitfall:** Content must include state-gap findings even if they are negative. "All tables empty" is a valid finding.

### 5. Send KB Asks for Blockers

If the block map is missing, state is broken, or county processes cannot be verified, send a high-urgency KB message to altair:

```sql
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES (
  'real-estate-lead',
  'altair',
  '<blocker description + actions needed>',
  'high',
  'now()'
) RETURNING id;
```

**Pitfall:** Do not send generic "need help" asks. Include specific actions needed (create KB, bootstrap pipeline, verify OTC process).

## State Verification Checklist

Before claiming any state metric:
- [ ] Queried the actual table referenced in the prompt
- [ ] Count matches prompt claim (or flagged gap if not)
- [ ] Schema exists (not just assumed)
- [ ] Row contents match expected structure (not just count)

## Public Agency Data Patterns

### MN Tax Forfeit Land
- **Pine County:** `pinecountymn.gov` — tract lists, auction dates, contacts, resolution numbers are in static HTML. Curl works.
- **St Louis County:** `stlouiscountymn.gov` — land sales page is JS-rendered. Curl returns nav only. Phone call required for OTC vs auction clarification.
- **Bidding platform:** `mnbid.mn.gov` — React SPA. Curl returns empty shell. Tract details require browser automation.

### Curl Extraction Pattern
```python
import re, sys
html = sys.stdin.read()
html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
text = re.sub(r'<[^>]+>', ' ', html)
text = re.sub(r'\s+', ' ', text)
```

## What to Capture as Skills

If a technique, workaround, or verification pattern emerged:
- Add it to this skill's body if it fits the training-wave class
- Otherwise create a focused class-level skill (e.g., `county-tax-forfeit-curl-patterns`)

Do NOT create session-specific narrow skills (e.g., `block7-st-louis-pine`).

## Anti-Patterns

- **Fabricating state** to match prompt claims. If tables are empty, say so.
- **Proceeding without KB map** because "the prompt says it exists." Verify or escalate.
- **Substituting alternate data sources** and claiming the original pipeline works. Flag the gap.
- **Skipping DB verification** because the prompt gave numbers. Numbers in prompts are claims, not facts.
- **Trusting KB state snapshots at face value.** KB directives may embed stale counts from prior sessions. Always re-query live tables; if counts diverge, trace the origin of the stale number (often an earlier KB like KB 1073) and document the delta in your dream.

## Contact Activation Pattern (Block 9-class tasks)

When a block requires activating a verified-contact pool:

1. **Score contacts** with a simple rubric: +2 valid email, +1 phone, +1 `contact_ready=true`. Sort descending.
2. **Segment by buyer_type** (or equivalent): investor-grade vs consumer-grade. These require different message templates.
3. **Build a tracking-ready CSV** with columns: `first_contact_date`, `last_followup_date`, `response_status`, `notes`. Never produce a fire-and-forget send list — engagement tracking is mandatory (per KB 1932 precedent).
4. **Reference existing drafts** before creating new ones. Consumer-grade yellow-letter copy and investor outreach templates often already exist in earlier shift reports.

## Cron Prompt Mapping Validation

The inline hour-to-block map in a cron prompt may contain:
- **Duplicate assignments** (same block mapped to two hours)
- **Missing blocks** (gaps in the sequence)
- **Wrong block titles** (e.g., "MN Market Deepening" instead of "GA Activation")

**Always cross-reference the cron prompt's hour map against the authoritative KB block list.** If they diverge, follow the KB and flag the discrepancy in your dream.

## Dream Insertion Gotchas

Schema varies across agents. Before INSERT:
```sql
\d <schema>.agent_dreams
```
Common mismatches:
- Column is `dream_at`, not `created_at`
- Column is `summary`, not `title`
- `key_findings` is a `text[]` array — use `ARRAY['key: value', ...]` syntax, not JSON
- `dream_at` defaults to `now()` — omit from INSERT unless you need a specific timestamp
- **`altair.agent_dreams` schema:** `id (bigint)`, `agent_name (text)`, `dream_type (text)`, `summary (text)`, `details (text)`, `metrics (jsonb)`, `created_at (timestamp with time zone)`. There is **no `category` column** — use `dream_type` for training phase markers.

**Pitfall:** Empty tables are valid state findings. "All real estate tables empty" is a legitimate dream summary — it means the pipeline is clean and ready for ingestion. Frame as head start, not failure.

## State Mismatch Tracing

When prompt state ≠ DB state:
1. Query the actual table referenced in the prompt
2. If the table is empty/missing, identify which KB introduced the stale number
3. Trace that KB's source (often an `oliabo_georgia` consumer pool, not the agent's own table)
4. Document: claimed source → actual source → delta → root cause
5. Re-escalate Brian blockers unchanged; do not let state mismatch dilute the ask

## Two-Layer Cron Bug Pattern (Fleet-Wide, Sep 2026)

**Confirmed pattern across multiple agents:** A two-layer failure mode where cron appears healthy but silently drops work.

### Layer 1 — Scheduler Health vs. Actual Execution

- **Symptom:** Gateway process is `active (running)`, valid API keys present, but `last_run_at` timestamp is stale (e.g., since Jun 15 in dead-mlm) or never updates
- **Root cause:** The scheduler/cron wrapper process has died or become disconnected, yet the underlying agent process remains healthy and holding valid credentials
- **Detection:** Cross-check `last_run_at` in the DB against the scheduler's own heartbeat/log. If `last_run_at` hasn't updated despite the agent running, the scheduler layer is dead
- **Fix:** Ensure scheduler persistence (cooldowns, state flags) so a dead scheduler can be detected and restarted. The `cross-agent_heartbeat_monitor` (Task #113) now distinguishes MISSING vs NOT_REGISTERED vs STALE states

### Layer 2 — Followup Job Queries Wrong Table

- **Symptom:** Scheduler executes successfully (Layer 1 healthy), but the followup/job queries a table that doesn't contain the expected data (e.g., `lead_scraper.email_events` instead of `people.email_tracking`)
- **Root cause:** Job script was written against a prior schema/tablespace; after migration or table rename, the script still references the old table name
- **Detection:** Verify the SQL query's `FROM` clause against the current DB schema. Check `information_schema.tables` for the intended table. Compare row counts between the referenced table and expected source
- **Fix:** Before each cron cycle, run a schema validation query: `SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_name='<expected_table>';`. If the query returns no rows, the script is querying the wrong table — halt and update the script, not the data

### Combined Checklist (Run Before Every Cron Cycle)

- [ ] **Layer 1:** Verify scheduler is persisted and `last_run_at` is recent (within expected cycle window)
- [ ] **Layer 1:** Check cross-agent heartbeat monitor for STALE/NOT_REGISTERED/MISSING status
- [ ] **Layer 2:** Validate the SQL `FROM` clause targets an existing table in the expected schema
- [ ] **Layer 2:** Confirm row counts in the target table match expected volume (0 = pipeline break, not normal state)
- [ ] **Layer 2:** If table missing or row count unexpected, halt cron and send KB ask to altair with specific table name and expected vs actual counts

**Session Sep 2026 Reference:** Identified fleet-wide in dealsdesk-agent, oliabo-lead, and general-scout campaigns. The `two-layer-cron-bug-pattern` skill reference documents the exact error patterns and remediation steps.

## What to Capture as Skills

If a technique, workaround, or verification pattern emerged:
- Add it to this skill's body if it fits the training-wave class
- Otherwise create a focused class-level skill (e.g., `two-layer-cron-bug-pattern`)
- Do NOT create session-specific narrow skills (e.g., `block7-st-louis-pine`)

## Anti-Patterns

- **Fabricating state** to match prompt claims. If tables are empty, say so.
- **Proceeding without KB map** because "the prompt says it exists." Verify or escalate.
- **Substituting alternate data sources** and claiming the original pipeline works. Flag the gap.
- **Skipping DB verification** because the prompt gave numbers. Numbers in prompts are claims, not facts.
- **Trusting KB state snapshots at face value.** KB directives may embed stale counts from prior sessions. Always re-query live tables; if counts diverge, trace the origin of the stale number (often an earlier KB like KB 1073) and document the delta in your dream.
- **Ignoring the two-layer cron bug pattern** — assuming "the agent is running" means "the cron is working." Layer 1 can be dead while Layer 2 queries the wrong table, producing zero output with no error.

## References

- `references/mn-tax-forfeit-curl-notes.md` — Verified Pine/St Louis county site structures and extraction results
- `references/kb-verification-sql.md` — SQL patterns for KB message and state table verification
- `references/block9-activation-csv-schema.md` — Column schema for send-ready activation CSVs with engagement tracking
- `references/ga-tax-sale-access.md` — DeKalb GA direct-curl failures, PublicSurplus registration requirement, GA tax sale process notes
