---
name: search-engine-research
description: SBOS weighted search cluster and deep research automation.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Search & Research Engine

Weighted search cluster with failover, deep research automation, content research pipeline for SBOS blogging/SEO.

## Check Instance Health

```sql
SELECT * FROM search_engine_health WHERE status='healthy' ORDER BY weight DESC;
```

Self-hosted Node Echo is primary (weight 10). 10/13 public instances were DOWN in Sep 2026 — never rely solely on public instances.

## Research Functions

| Function | Purpose |
|----------|---------|
| `smart_search()` | Weighted search, Gemini Pro fallback |
| `execute_deep_research()` | Full research session creation |
| `research_content_pipeline()` | Keyword gap + competitor + SEO |
| `cron_deep_research_daily()` | 6-hour cycle |
| `handle_research_request()` | Entry point for Brian search requests |

## Gemini Pro Integration — Manual Loop (Zero Cost)

Brian buys the web-based Gemini Pro. Workflow: Brian copies prompt → gemini.google.com → pastes response back → Altair scrutinizes → ingests.

### Why Manual?
- Zero cost (no API spend)
- Brian scrutinizes AI output as "junior advisor"
- Gemini can be wrong about our ecosystem — 10 scrutiny rules enforce reality

### Scrutiny Rules (10 loaded in DB)

CRITICAL (auto-reject):
1. no_new_models — Rejects Anthropic/Claude/OpenAI/paid APIs
2. no_hermes_upgrades — Rejects Hermes upgrades  
3. no_made_up_dollars — Rejects invented revenue figures
4. respect_checkbook_boundaries — Rejects revenue outside 4 checkbooks

HIGH (flag for review):
5. no_conflation_of_events — Console Room 2027 ≠ Guitar 2028 ≠ Move ≠ Hardware
6. no_fake_apis — Flags APIs not in our stack
7. validate_hardware_specs — DDR4/DDR5, RDIMM/UDIMM, PCIe vs our docs
8. verify_timelines — Move Feb-Apr 2027, Console Room Jan 22-24 2027, Guitar 2028

MEDIUM (flag for review):
9. respect_agent_boundaries — Tasks for non-existent agents
10. respect_initiative_hierarchy — Goals without initiative context

### Functions

| Function | Purpose |
|----------|---------|
| `gemini_create_prompt(prompt, type, context)` | Creates queue entry with ecosystem context + scrutiny rules |
| `gemini_prompt_for_brian(queue_id)` | Returns formatted text for Brian to copy-paste to Gemini |
| `gemini_ingest_response(queue_id, response)` | Ingests Gemini response, creates scrutiny log entries |
| `gemini_evaluate_scrutiny(queue_id, evaluations)` | Altair evaluates scrutiny results, finalizes status |
| `gemini_research_cycle(cycle)` | Automated research cycle (daily/quarterly/hourly) |
| `gemini_to_blog_pipeline(session_id)` | Converts research → content briefs |
| `gemini_fallback_search(query)` | When all search engines fail |

### Tables

| Table | Purpose |
|-------|---------|
| `gemini_manual_queue` | Prompts, responses, status |
| `gemini_scrutiny_rules` | 10 rules with severity, auto_reject, check_prompt |
| `gemini_scrutiny_log` | Audit trail of every evaluation |

### Usage

```sql
-- 1. Create prompt
SELECT gemini_create_prompt('What are top MLM comp trends?', 'market_analysis');
-- Returns queue_id (e.g., 1)

-- 2. Get formatted prompt for Brian
SELECT gemini_prompt_for_brian(1);
-- Copy output → gemini.google.com

-- 3. After Brian gets Gemini response, ingest
SELECT gemini_ingest_response(1, 'Gemini response text...');

-- 4. Evaluate scrutiny (Altair reviews, confirms or flags)
SELECT gemini_evaluate_scrutiny(1, '[
  {"rule_name": "no_new_models", "passed": true, "finding": "No paid APIs", "action": "pass"},
  {"rule_name": "no_made_up_dollars", "passed": false, "finding": "Invented revenue", "action": "flag"}
]'::jsonb);

-- 5. View pending
SELECT * FROM v_gemini_pending;
```

### View

`v_gemini_pending` — Shows all pending/in-review items with prompt previews.

## Key Pitfalls

**Pitfall: Never rely solely on public SearXNG.** Self-host Node Echo as primary (weight 10). 10/13 public instances were DOWN in Sep 2026 — auto-recovery exists but health checks catch failures, not total outages.
**Pitfall: Deep research needs explicit triggers.** No passive listener — call execute_deep_research() or cron_deep_research_daily().
**Pitfall: Campaign research requires blog output.** No linked blog posts → blocked_no_blog status.
**Pitfall: Gemini Pro is junior advisor.** Always run scrutiny — it hallucinates APIs, invents revenue, conflates events.
**Pitfall: Gemini Pro runs MANUAL (zero cost).** Brian copies prompt → gemini.google.com → pastes response back. NO API keys. Functions gemini_create_prompt(), gemini_prompt_for_brian(), gemini_ingest_response(), gemini_evaluate_scrutiny() manage the loop. gemini_research_cycle() only queues topics — does NOT call Gemini.
**Pitfall: Scrutiny rules catch errors in ANY input.** Gemini responses, human-synthesized analysis, Brian's own summaries all get checked. Caught in Sep 2026: hardware specs not in inventory (Tesla M40s, Intel S3610/S3710), fictional agent personas not in delegation_worker_types, unverified salary claims as revenue data.
**Pitfall: financial_blockers has NO checkbook column.** Use funding_source (text) instead. Budget tracking uses stream_budgets per checkbook — blockers are separate. See references/financial-blocker-schema.md

## References
- `references/research-engine-overview.md` — Full architecture
- `references/campaign-blog-dependency.md` — Enforcement pattern