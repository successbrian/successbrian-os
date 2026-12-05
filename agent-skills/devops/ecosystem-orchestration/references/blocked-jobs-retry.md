# Blocked Jobs Retry Pattern

## Overview

Cron jobs failing with HTTP 402/429 errors (rate limit exceeded, insufficient balance) can be automatically retried using a DeepSeek fallback provider.

## Retry Script

**Location:** `/home/successbrian/.hermes/profiles/altair/scripts/retry_blocked_jobs.py`

### Key Implementation Details

1. **Find blocked jobs:** Filter jobs with `last_status='error'` and error message containing '402' or '429'
2. **Null handling:** Always use `job.get('workdir') or '/default'` instead of `job.get('workdir', '/default')` — JSON null values return None, not missing key
3. **Provider fallback:** Run with `--provider deepseek -m deepseek/deepseek-chat` to bypass exhausted primary providers
4. **Skills passthrough:** Comma-separated skills string passed via `--skills` flag

### Pitfall: Null Workdir Causes TypeError

```python
# WRONG — fails when workdir is null in JSON
workdir = job.get('workdir', '/default')  # Returns None for JSON null

# RIGHT — handles both missing key and null value  
workdir = job.get('workdir') or '/default'
```

### Knowledge Bridge Schema

**Table:** `altair.knowledge_bridge`

Columns: `from_agent`, `to_agent`, `category`, `title`, `detail`, `urgency`, `actionable`

```sql
INSERT INTO altair.knowledge_bridge 
  (from_agent, to_agent, category, title, detail, urgency, actionable)
VALUES ('meghan', 'altair', 'pipeline', 'Status update', 'All green', 'routine', true);
```

### Fix Applied

- 2026-07-10: Fixed `retry_blocked_jobs.py` line 45 to handle null workdir values
- Fixed `pipeline_report_to_kb.py` to use correct column names matching schema

## Cascading Pipeline Failure Pattern (Discovered Jul 18, 2026)

### The Problem
When multiple agents in a dependency chain share the **same primary API provider/account**, a single provider failure (balance exhausted, rate limit) cascades across the entire pipeline:

**SEO → Blog Pipeline Chain (2am-5am):**
```
SEO 2am (research)     → OK (provider works)
SEO 3am (score)        → 402 FAIL → no winning keyword
SEO 4am (brief)        → 402 FAIL → no content brief
Blog 3am (brainstorm)  → 402 FAIL → no topics
Blog 4am (draft)       → 402 FAIL → no article (needs SEO brief)
Blog 5am (handoff)     → OK but EMPTY → queues 0 articles + 3 ideas
```

**Root cause:** Both `seo-specialist` and `blog-specialist` profiles use `deepseek-v4-pro` via `provider: deepseek` as primary. Single DeepSeek account balance exhaustion kills 4 of 6 jobs in the chain.

### Detection Pattern
Query `jobs.json` for jobs with:
- Same `provider: "deepseek"` AND `model: "deepseek-v4-pro"`
- Consecutive schedule slots (3am, 4am) showing `last_status: "error"` with `402`
- Downstream jobs (5am) showing `last_status: "ok"` but producing empty output

### Mitigation Strategies

1. **Provider diversity in critical chains:** Assign different primary providers to sequential agents (e.g., SEO on DeepSeek, Blog on Groq/Gemini/local)
2. **Fallback provider per job:** Add `fallback_provider` and `fallback_model` fields to job definitions for auto-retry
3. **Pipeline health check job:** Run before chain starts — verify API balance/credits for all providers in chain
4. **Cross-agent dependency validation:** 5am handoff job should verify 4am brief exists before attempting queue insert

### Knowledge Bridge Entry Template
```sql
INSERT INTO altair.knowledge_bridge 
  (from_agent, to_agent, category, title, detail, urgency, actionable)
VALUES ('meghan', 'altair', 'pipeline', 
  'Cascading 402 failure in SEO→Blog chain',
  'DeepSeek balance exhausted at 3am/4am. SEO 3am/4am + Blog 3am/4am all failed. 5am handoff ran but queued empty. Need provider diversity or balance top-up.',
  'high', true);
```