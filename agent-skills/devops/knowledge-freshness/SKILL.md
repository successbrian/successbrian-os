---
name: knowledge-freshness
description: Re-check cadence for rules/data; flag stale items to re-ask.
version: 1.0.0
tags: [knowledge, freshness, reverification, postgres, anythingllm, cadence]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Knowledge Freshness — Re-verification Cadence

## Why
Brian's ecosystem changes very fast. Rules, decisions, specs and data go stale
silently, then drift into contradiction (two docs that disagree, an agent
faithfully following an old rule). This system tracks every piece of data with a
re-check cadence and surfaces expired items so Brian re-confirms them BEFORE they
go wrong. It attacks contradiction at the source rather than detecting it after
the fact.

## The Registry
`ecosystem_central.altair.recheck_registry` — one row per piece of data/rule to
re-verify.

Columns: `id`, `subject` (short label), `content` (rule text, or NULL if it lives
in a source doc), `category`, `source` (where it came from), `cadence_days`
(INTEGER, default 14), `cadence_label` ('14d'/'monthly'/'quarterly'/'annual'/'never'),
`last_verified_at` (TIMESTAMPTZ), `status` ('active'|'pending_recheck'|'dropped'|'superseded'),
`verified_by` (default 'brian'), `note`, `created_at`, `updated_at`.

## Cadence model
- Default 14 days, everywhere.
- Overrides Brian sets case-by-case: monthly (30), quarterly (90), annual (365),
  or NULL = never re-check.
- `last_verified_at` = when Brian last confirmed it still holds. NULL means
  "never verified" → due immediately.

## Status flow
`active` → past due → `pending_recheck` → Brian answers confirm/change/drop →
update content + `last_verified_at = now()` → back to `active`. Or `dropped`.

## Due-scan query (daily)
```sql
SELECT * FROM altair.recheck_registry
WHERE status = 'active'
  AND (last_verified_at IS NULL
       OR (cadence_days IS NOT NULL
           AND last_verified_at + (cadence_days || ' days')::interval <= now()));
```
Flip due rows to `pending_recheck`, then re-ask Brian ONE at a time (his style).

## Discrepancy-detection pipeline (who does what)
For finding CONFLICTS (not just staleness) across a knowledge base:
1. **Sonic / Einstein (big local model)** — BROAD scan, flag candidate discrepancies.
   Needs a retrieval layer to narrow first: no model fits the whole corpus in one
   context; retrieval pulls relevant subsets, then the big model reads them.
2. **Chuck (2B)** — PAIRWISE confirm: "do these two already-surfaced claims
   conflict?" Low-ambiguity, fixed-output, 98%-achievable, cheap enough to run
   over every candidate pair. (See model-fleet skill for Chuck's 98% tiering rule.)
3. **Deterministic search** — EXACT locations. Once a conflict is confirmed, grep/
   embeddings for the literal values return exact doc ID + line. A model pointing
   at a location can hallucinate; search cannot. Let models JUDGE, let search LOCATE.

## Bootstrap sweep (AnythingLLM → registry)
One row per unique piece of data, deduped by source URL. Exact SQL + reality facts
in `references/anythingllm-sweep.md`.

## KB Audit Protocol — Large Document Store Survey

For full AnythingLLM store audits (~93K files), see `references/kb-audit-protocol.md`.
**Use when:** Auditing the AnythingLLM store for staleness, contradictions, gaps, and strategic observations.
The protocol: Structural reconnaissance → Signal filtering → Parallel deep read → Cross-reference discrepancy detection → Digest + dream.
Key insight from Sep 16 2026 audit: date drift is PERVASIVE (April-May docs treated as current in September). `raw-*` files are NOT uniformly fluff — real decisions hide under `raw-*` names. NEVER blanket-purge.

## Pitfalls
- **Volatile state must be verified LIVE, never hardcoded.** API balances, service
  statuses, queue depths, counts — anything that changes on its own — go stale silently
  and emit false signals. Live case (Sep 16 2026): SOUL.md/memory carried "DeepSeek
  balance −$0.35 → hard stop" for ~a week while the live API returned $48.70 available;
  the balance-check script had hardcoded "DEPROVISIONED/0" and never hit the real
  endpoint. Rule: for volatile values, persist the SOURCE (endpoint + how to query it)
  and a pointer — not the number. Query live at read time; treat any hardcoded
  balance/status older than its natural refresh window as suspect.
- **AnythingLLM content is NOT in the DB.** `workspace_parsed_files` and
  `cache_data` are both EMPTY. Actual text lives in source files on disk
  (`metadata->>'url'` points to them). `document_vectors` holds 7,382 embedding
  chunks, not full text.
- **`workspace_documents.metadata` is TEXT, not JSONB** — cast it:
  `metadata::jsonb->>'url'`.
- **The "69K documents" figure is STALE.** Actual: ~720 docs / 16 workspaces /
  7,382 chunks. Re-verify counts against the live DB before scoping work.
- **`people.people` lives in the `people` schema, NOT public.** The enrichment
  queue is `people.tasks` (schema `people`). Wrong-schema guesses produce
  "relation does not exist".
- **Cross-database sweep** (anythingllm DB → ecosystem_central DB): there is no
  cross-DB join without FDW. Use server-side `COPY (SELECT ...) TO '/tmp/x.csv'`
  from the source DB, then `COPY table (...) FROM '/tmp/x.csv'` in the target DB.

## KB Audit Protocol — Large Document Store Survey

For full AnythingLLM store audits (~93K files), see `references/kb-audit-protocol.md`.
**Use when:** Auditing the AnythingLLM store for staleness, contradictions, gaps, and strategic observations.
The protocol: Structural reconnaissance → Signal filtering → Parallel deep read → Cross-reference discrepancy detection → Digest + dream.
Key insight from Sep 16 2026 audit: date drift is PERVASIVE (April-May docs treated as current in September). `raw-*` files are NOT uniformly fluff — real decisions hide under `raw-*` names. NEVER blanket-purge.
