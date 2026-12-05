# AI Scout Ad-Hoc Session — 2026-09-17

## Context
User requested AI lead scouting across Reddit, Twitter, YouTube, Quora (5-10 prospects, names+emails).

## Platform Verification (Confirmed Dead)
- Reddit: ❌ DEAD (login wall, JSON API 302→HTML, 403 on old.reddit)
- Twitter/X: ❌ DEAD (login required, 401, Nitter mirrors empty)
- YouTube: ❌ DEAD (platform homepages only, Data API returned 0 leads)
- Quora: ❌ DEAD (search backend returns nothing)
- HN Algolia Show HN: story_text empty for AI posts

## Working Method Used
GitHub commit harvesting — 6 repos cloned with `--filter=blob:none --no-checkout --depth 200`:
1. patchy631/ai-engineering-hub (37K★) — AI education
2. langfuse/langfuse (34K★) — LLM observability
3. deepset-ai/haystack (26K★) — AI orchestration
4. vercel/ai (26K★) — TypeScript AI toolkit
5. comet-ml/opik (22K★) — LLM eval/monitoring
6. mastra-ai/mastra (28K★) — TypeScript AI framework

## Results
- 6 repos scanned → 33 raw leads → 10 qualified → 10 inserted (IDs 290639537–290639546)
- All 10/10 with verified emails (6 gmail, 2 @vercel.com, 1 @hey.com, 1 business domain)
- 0 DB dupes, 0 garbage inserts
- Top repos: deepset-ai/haystack (5 qualified), mastra-ai/mastra (3 qualified)

## Infrastructure Notes
- GitHub API rate limit: 60/60 (used 4 search queries, ~56 remaining)
- Extraction: `/tmp/ai_extract.py` → `/tmp/ai_leads.json` (33 qualified)
- Selection: `/tmp/ai_select.py` (quality filter — distinctive names, score >=3)
- Insert: `/tmp/ai_insert_pipeline.py` — psql `-q -t -A -f` with RETURNING id + currval pattern
- All inserts verified via JOIN query on people.people x people.emails

## Key Takeaway
Same pattern as Sep 16 ad-hoc: all 4 social platforms dead, GitHub is sole working source. Selection via quality scoring (not volume) yielded 10/10 clean from 33 candidates.
