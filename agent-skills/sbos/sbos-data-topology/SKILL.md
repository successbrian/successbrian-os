---
name: sbos-data-topology
description: "Use when locating SBOS data. Tables + schema constraints."
version: 1.1.0
author: Altair / SuccessBrianOS
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Data Topology

Where SBOS data ACTUALLY lives and the schema constraints for reading/writing it. The old assumption (`public.initiatives` / `public.goals` in the `altair` DB) is WRONG — they moved to `ecosystem_central`. **Connection: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`**. SBOS tables are in the `successbrian_os` schema within `ecosystem_central` — NOT a standalone `successbrian_os` database. The `successbrian_os` database does NOT exist; the views are at `successbrian_os.v_sbos_stale_tasks`, etc. under `ecosystem_central`. Key tables: `successbrian_os.tasks` (live execution queue), `successbrian_os.sbos_goals`, `successbrian_os.sbos_projects`, `successbrian_os.v_sbos_stale_tasks`, `successbrian_os.v_sbos_stale_projects`, `successbrian_os.v_sbos_progress_rollup`.

## Critical Data Gaps (verified live, read-only, updated 2026-09-20)

### Gap 1: keyword_inventory has zero blog_id population
- 0 / 15,145 rows have `blog_id` set despite FK → `blog_ideas(id)` existing in schema
- `keyword_engine.py` never sets `blog_id`; `blog_ideation.py` never references `keyword_inventory`
- **Fix (P0, safe):** `UPDATE public.keyword_inventory ki SET blog_id = bk.blog_id FROM public.blog_keywords bk WHERE bk.keyword_phrase = ki.phrase AND ki.blog_id IS NULL;`
- **Result after fix (exact match):** 11/15,145 rows linked (MoreMito, LifeVantage, Plexus, Isagenix, USANA keywords)
- **Case-insensitive variant** (`lower(ki.phrase) = lower(bk.keyword_phrase)`) yields same 11
- **Verification:** `SELECT COUNT(*) FROM keyword_inventory WHERE blog_id IS NOT NULL;` → 11 after backfill

See `references/keyword-phrase-matching-techniques.md` for full analysis.

### Gap 2: keyword_inventory ↔ blog_keywords share near-zero data (CONFIRMED 2026-09-20)
- Exact and case-insensitive phrase matching: 11 overlapping phrases
- Remaining ~15K inventory rows use lowercase abbreviated phrases; blog_keywords uses title-case
- **Match hierarchy** (try in order):
  1. Exact match: `ki.phrase = bk.keyword_phrase` — 11 hits
  2. Case-insensitive: `lower(ki.phrase) = lower(bk.keyword_phrase)` — 11 hits (same set)
  3. Substring: `ki.phrase ILIKE '%' || bk.keyword_phrase || '%'` — 13 hits (includes 2 extras)
- blog_keywords (98 rows) ↔ keyword_inventory (15,145 rows): bridge is thin — 11/15,145 = 0.07%

### Gap 3: blog_state vs blog_ideas - Two ID spaces

**Critical Bug**: `blog_state.blog_id` is NOT `blog_ideas.id`.

- `blog_ideas` has 6 rows (IDs 1-6) representing actual blog ideas
- `blog_state` has 76 rows with `blog_id` values 26, 68, 98, ... (NOT 1-6)
- 70 of 76 `blog_state` rows are Initiative 15 "Architecture Flip" goals — NOT blogs
- **Fix**: Use `scripts/sbos_blog_keyword_sync.py` to populate `blog_state.blog_idea_id`

### Gap 4: sbos_blog_module_sync.py ownership bug
**CRITICAL**: Do NOT use `goals.created_by` to determine blog ownership.

- `goals.created_by` = goal creator (altair=70)
- Actual blog ownership = `initiatives.lead_agent` (content=5, lyra=1, altair=0)
- Fix in `sbos_blog_module_sync.py` line 218: join through `initiatives.lead_agent`

## Canonical SBOS-Blogging Integration (Post-Audit Fixes)

### Ownership Resolution
**Critical Bug**: Do NOT use `goals.created_by` to determine blog ownership. This incorrectly attributes 70 blogs to Altair (goal creator) when actual ownership is:
- Content agent: 5 blogs (goals where Content is lead_agent)
- Lyra agent: 1 blog (goal where Lyra is lead_agent)  
- Altair agent: 0 blogs (Altair creates goals but does not own blogs)

**Fix**: Use `initiatives.lead_agent` joined through `brian_goals.initiative_id` OR an explicit blog ownership field when available. Validate against live ownership tables.

### Keyword Mapping Strategy
**Problem**: Phrase mismatch prevents linkage:
- `keyword_inventory.phrase`: "compensation plan" (core intent)
- `blog_keywords.keyword_phrase`: "MoreMito compensation plan review" (extended format)

**Canonical Approach**:
1. Normalize both phrases (lowercase, trim, collapse whitespace)
2. Match on normalized core intent
3. Require exact normalized match OR explicit alias mapping
4. Never use broad substring matching (`ILIKE '%' || candidate || '%'`) as it causes false positives

### Decision Tracking
Use `successbrian_os.content_decisions` table to record:
- Why keywords were selected/deferred/rejected
- Associated opportunity scores and rationales
- Decided by agent (typically altair for coordination)
- Action taken flags for downstream processing

This table must NOT bypass Brian's review gate in blog_manager.

### Dashboard Integrity
The `blog_keyword_dashboard` view provides the SBOS control-plane view:
- Links blog_state → blog_ideas → blog_keywords → keyword_inventory → blog_content_plan
- Shows winning keywords (opportunity_score >= 3.0) and draft content counts
- Displays top opportunities and content pipeline status

### Verification Protocol
Before reporting integration success:
1. Run sync in dry-run mode
2. Verify every populated blog_id references a real blog
3. Verify every populated keyword_inventory_id references a real keyword
4. Check for ambiguous mappings and report separately
5. Confirm idempotency by comparing pre/post sync hashes

## Shell escaping in psql (IMPORTANT)

When running `psql` commands via `terminal()`, **bash expands `$0`, `$1`, etc.** before psql sees them. This corrupts data (e.g. `$0` → `/usr/bin/bash`, the shell path). Always escape dollar signs in SQL strings:
- Use `\\$0` instead of `$0` inside double-quoted SQL
- Or wrap SQL in single quotes: `psql -c 'INSERT ... $0 ...'` (single quotes prevent bash expansion)
- Verify after writing: `SELECT content FROM table WHERE id = X;` — check that `$0` wasn't corrupted.

## Task Routing Tables — Two Parallel Queues (CRITICAL)

**Two parallel task tables exist — the split status convention is the problem:**

### `public.sbostasks` (canonical)
- `status`: `'pending', 'active', 'done', 'failed', 'blocked', 'cancelled'`
- Dispatcher reads `'backlog'`, workers read `'pending'` → STALING RISK

### `successbrian_os.tasks` (live execution queue)
- `status`: `'pending', 'backlog', 'in_progress', 'completed', 'failed', 'at_risk', 'blocked', 'archived', 'cancelled', 'active'`
- `priority`: TEXT (`'critical','high','medium','low','normal'`) OR mixed INTEGER values (1,2,4,5)
- Root cause: status split causes queue stall

### Minimal Fix
1. Unify status: Change `'backlog'` → `'pending'` in dispatcher
2. Fix sequence: `SELECT setval('public.sbostasks_id_seq', (SELECT MAX(id) FROM public.sbostasks))`
3. Fix `altair_intake.py`: Use `nextval('successbrian_os.tasks_id_seq')` instead of `MAX(id)+1`

## Integration rule
Before assuming where a table lives, check the actual DB — table names migrated across databases and
older skills still point at stale locations. For initiative/goal consolidation workflow, see the
`sbos-upgrade-intake` skill (note: it may still reference `public.initiatives`; the real home is
`ecosystem_central.initiatives` + `brian_goals`).