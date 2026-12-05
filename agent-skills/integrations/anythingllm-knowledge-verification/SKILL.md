---
name: anythingllm-knowledge-verification
description: Verify AnythingLLM knowledge by age, contradictions, gaps.
version: 1.0.0
tags: [anythingllm, knowledge-base, verification, freshness, contradiction, cleanup, sbos]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM Knowledge Verification

Full workflow for keeping Brian's AnythingLLM knowledge base fresh, consistent, and complete. Consolidates the Sep 2026 design: age-based re-verification, contradiction detection, cleanup, gap analysis, and SBOS task writing.

## CRITICAL CONTEXT (Sep 2026)
Altair (this Hermes agent) is chief architect alongside Brian. The KB has three age layers:
1. **Pre-AnythingLLM laptop era** — .md files categorized into folders on Brian's laptop hard drive, created with Kimi/Kilo Code tools (~a year old). OLDEST.
2. **AnythingLLM era** — imported into AnythingLLM, still pre-Altair.
3. **Altair era** — current.

Everything pre-Altair is a stale candidate, NOT source of truth.

**Advisor hierarchy (current):** Altair + Brian = architects (the deciders). External AI models are JUNIOR ADVISORS consulted when needed — Gemini Pro (most frequently used), then Kimi, MiniMax, Grok, and others. The old "Kimi as Digital Architect / Kilo as General Contractor / only Kimi maintains MD files" model is DEAD.

## When to use
- Brian asks to verify / re-check / clean the knowledge base.
- Daily or weekly freshness sweep.
- After discovering contradictions or stale data.

## The data landscape (verified Sep 2026)

- **AnythingLLM Postgres DB** (`anythingllm`):
  - `workspace_documents` — ~720 rows = ACTIVE workspace links ONLY, NOT the full store. Columns are camelCase: `workspaceId`, `filename`, `docpath`, `metadata` (TEXT holding JSON — cast with `metadata::jsonb`).
  - `document_vectors` — ~7,382 embedding chunks (metadata only, no text).
  - `workspaces` — 16 rows. KNOWN ISSUES: "PC Builds & Hardware" is DUPLICATED (ids 53 + 54); "test" (slug `successbrian-ecosystem`) holds 218+ real docs under a junk name.
- **Raw document text (the REAL store)**: `/home/successbrian/anything-llm/storage/documents/custom-documents/*.json` — ~93,498 files. Each is JSON; the full text lives in the `pageContent` field. Filename = `{original}-{uuid}.json`.
- **Vector store**: `/home/successbrian/anything-llm/storage/lancedb/*.lance`.
- **Ingest hotdir**: `/home/successbrian/anything-llm/collector/hotdir/` — files are CLEARED after ingestion, NOT lost. They become the storage/documents JSON.

KEY INSIGHT: `workspace_documents` (720) is a tiny slice. The full store is ~93K files, but most are agent log sweeps (`raw-*-sweep-*.json`, `raw-ma2-*-sweep-*.json`) — transient noise, NOT data to re-verify. The real re-verify corpus = decision/rule docs (ECOSYSTEM_BIBLE, SOUL.md, AGENTS.md, campaign blueprints, business templates, SOPs).

## 1. Age-based re-verification

Registry table: `ecosystem_central.altair.recheck_registry`

Columns: `subject`, `content`, `source`, `category`, `cadence_days` (default 14), `cadence_label` ('14d'/'monthly'/'quarterly'/'annual'/'never'), `last_verified_at`, `status` (active | pending_recheck | dropped | superseded), `verified_by`, `note`, `created_at`, `updated_at`.

Cadence rules (Brian, Sep 2026):
- Default 14 days — the ecosystem moves fast.
- Brian overrides case-by-case: monthly (30), quarterly (90), annual (365), never (NULL).
- Anything 14+ days old likely needs to be re-asked and re-verified.

Due scan query:
```sql
SELECT * FROM ecosystem_central.altair.recheck_registry
WHERE status = 'active'
AND (last_verified_at IS NULL
     OR (cadence_days IS NOT NULL AND last_verified_at + (cadence_days || ' days')::interval <= now()));
```

Re-ask / surfacing cadence (Brian, Sep 2026):
- **To Brian: ONE issue at a time.** Never batch multiple issues or questions in a single message to Brian.
- **To Gemini (external model): 15 questions at a time, WITH context.** Batch for the research handoff.

Re-ask flow:
1. Scan → flip due items to `pending_recheck`.
2. Present: "On [date] you locked [subject]. Still moving forward with it?"
3. Brian answers confirm / change / drop.
4. Record: confirm → reset `last_verified_at = now()`; change → update content + reset; drop → `status = 'dropped'`.

BOOTSTRAP GAP: the registry was seeded from `workspace_documents` (720), which undercounts. Rebuild against the full storage/documents store, filtered to real decision docs, before trusting counts.

## 2. Contradiction detection (the "14B vs 13B" problem)

Three-tier funnel:
1. **Sonic/Einstein (broad)**: flag candidate conflicts. Not one pass — retrieval-narrow-then-read over slices.
2. **Chuck (2B, pairwise)**: "do these two specific claims conflict?" at 98%. Output: conflict / no-conflict / same-value-different-wording / different-entity.
3. **Deterministic locate**: grep/embedding search for the literal values → exact doc IDs + line numbers. Models hallucinate locations; search does not.

## 3. Cleanups
- Dedupe by source URL: `SELECT count(DISTINCT metadata::jsonb->>'url') FROM workspace_documents;`
- Rename "test" workspace → successbrian-ecosystem.
- Merge duplicate "PC Builds & Hardware" workspaces (ids 53 + 54).
- Remove orphaned `raw-*-sweep-*` logs (agent output, not decisions).

## Fluff retention (extract-then-discard, 30-day rule)
**CRITICAL (Sep 2026 near-miss): `raw-*` is NOT uniformly fluff.** Real signal (decisions, SOPs, directives) hides under `raw-*` names — 24 real decisions nearly got purged. NEVER blanket-purge `raw-*`. Default = HOLD; only delete what's positively confirmed empty.

**READ + CAPTURE before delete, ALWAYS (Brian, Sep 2026):** never delete anything just because it's old or matches a pattern. The extraction pass must READ every file and CAPTURE important details first — leads, decisions, numbers, findings, non-boilerplate — into proper storage. Only after extraction is complete does the shell get deleted. Sampling is not reading; a pattern match is not a read.

Most-likely-empty patterns: `raw-vendor-*`, `raw-inventory-*`, `raw-meghan-alpha-memory-*`. But even these go through the read+capture pass before deletion — they are NOT auto-deleted on pattern alone.

Rule (Brian, Sep 2026): **extract the needed facts, then discard — don't hold fluff older than 30 days.**

Extraction tiers (Brian, Sep 2026):
1. **Potential leads → extract IMMEDIATELY upon discovery**, NOT on the fluff window. Leads decay in value; a lead left to age in a sweep log is a wasted opportunity. Leads go straight to the leads pipeline at discovery — never allowed to sit in fluff.
2. **Decisions/numbers/findings → extract within 30 days** (the fluff mining window).
3. **Pure noise → purge after 30 days.**
- EXTRACT FIRST: mine fluff for needed facts (leads w/ contact info, decisions/numbers, research findings) into proper storage BEFORE discarding. The 30-day window is the mining window, not just a timer.
- Triage: Chuck (2B) tags raw-* files 'has-fact' vs 'noise' (mechanical, 98%); Penny (7B) / junior advisor extracts facts from the flagged subset.
- Enforce: purge cron is PAUSED until the read+capture extraction pass is built and wired as a gate. Deletion fires only on files already read + captured, never on age/pattern alone.
- Signal is NEVER auto-purged — it goes through the cadence re-verification instead.
- Wordy-but-empty "real" docs (semantic fluff) are caught by the contradiction/scan pass, NOT this deterministic purge.

## 4. Gap analysis
- Missing enrichment fields per lead (no instagram, no summary, no followers, bio link untraced).
- Missing rules/decisions in the KB.
- Missing data contracts.

## 5. Deep-dig decision
Quick re-ask vs deep dig: single fact/rule → quick re-ask. Contradiction or a cluster of stale items → deep dig (spawn a research pass; see deep-research-methodology).

## 6. SBOS task writing
Write findings to `ecosystem_central.public.action_items` — NOT `altair.action_items` (that's a separate stale table with a DIFFERENT schema and NO worker_type column). Live columns: `description`, `domain`, `priority`, `worker_type`, `status`, `notified_at`, `created_at`, `completed_at`, `created_by`.

`worker_type` MUST be one of (verify via `SELECT worker_type FROM delegation_worker_types`): altair, analyst, dealsdesk, developer, fixer, monitor, oliabo-lead, orchestrator, scout, writer. Never 'brian' (unless truly Brian), never model names (deepseek-v4-pro / penny / morpheus are NOT worker_types).

Priority taxonomy: on_fire / critical / urgent / now / high / today / this_week.

```sql
INSERT INTO public.action_items (description, domain, priority, worker_type)
VALUES ('fix the thing', 'anythingllm', 'this_week', 'altair');
```

## 7. Model routing (98% principle)
- **Chuck (2B)** = only jobs a fine-tuned 2B hits 98% on (low-ambiguity, fixed-output).
- **Penny (7B)** = next up when below 98%.
- **Sonic/Einstein** = broad scans, judgment, question formulation.
- **Morpheus / Atlas** = scoring, deep reasoning, quality gate.

## Pitfalls
- Don't confuse `workspace_documents` (720 active links) with the ~93K-file store.
- `metadata` is TEXT, not jsonb — always `metadata::jsonb->>'url'`.
- Never let a model "find the location" — use deterministic search for exact references.
- Original files are not lost — they're JSON in storage/documents with text in `pageContent`.
- 93K files are mostly agent sweep noise; filter to real decision docs before re-verifying.
