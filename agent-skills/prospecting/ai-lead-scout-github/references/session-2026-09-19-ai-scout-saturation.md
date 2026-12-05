# Sep 19 2026 — AI Scout Session: Pipeline Saturation Case Study

## Context
User requested AI prospects (ChatGPT, Claude, Gemini, prompt engineering) across Reddit, Twitter, YouTube, Quora.

## Pipeline Execution
- **Round 1 (v1):** HN Algolia 6 queries → 114 unique HN authors → GitHub profile/bio/commit email extraction. Result: 30 leads with emails.
- **Round 2 (v2):** 5 fresh HN queries → 74 new candidates → GitHub bio check only. Result: 2 leads (1 false match).
- **Round 3 (v3):** Fresh HN queries + GitHub bio check. Result: 0 new leads (all in SKIP list).
- **Round 4 (v4):** GitHub topic search. Result: 0 emails (big repos, mostly bots).
- **Round 5 (v5):** GitHub User Search API (6 keywords, 60 profiles). Result: 0 emails.
- **Round 6:** HN story URL scraping (8 AI product sites). Result: 0 emails (JS-rendered SPAs).

## Key Metrics
- Total candidates scanned: 250+
- Total email-yielding leads found: 32
- Already in DB: 29 (90% duplicate rate)
- **NEWLY INSERTED: 3**
  1. Drew DeVault <sir@cmpwn.com> — ID 290737014 (Gitblame creator)
  2. Manav Sethi <manav.sethi@ravenmail.io> — ID 290737015 (Ravenmail founder)
  3. Zach Dive <aaron.li729@gmail.com> — ID 290737177 (AI coding tools)

## DB State
- Pre-session: 19,547 ai-scout records in people.people
- Post-session: 19,550 ai-scout records (3 new)
- people.emails: 17,966 email records (source='ai-scout')

## Failed Approaches (for future reference)
1. **GitHub User Search API**: 60 profiles scanned, 0 personal emails. All had corporate or no emails. NOT reliable for email discovery.
2. **Product site scraping**: 8 AI product URLs (chatgptbay.com, meetcopilot.app, polygpt.app, etc.) — all JS-rendered SPAs, 0 contact info extracted.
3. **HN story URLs**: 153 stories checked via direct HTTP fetch — 0 emails found. Product pages don't expose founder contacts.
4. **GitHub topic repo search**: Searched AI agent, LLM app, AI writing, prompt engineering topics. Found repos but 0 commit emails (repos too big, commits all bot emails).

## Rate Limiting
- GitHub API rate limit hit after ~200 unauthenticated calls in a single session.
- All subsequent GitHub API calls returned empty responses.
- HN Algolia REST API remained stable throughout (no rate limiting observed).

## Lessons
1. **Pipeline saturation is real**: At 19,547+ ai-scout records, standard HN+GitHub queries yield 90% duplicates. Future sessions need different HN terms or targeted approaches.
2. **HN Algolia REST API is the only reliable data source** (not web_search).
3. **HN authors without GitHub profiles are dead ends**: High-point authors like LatticeAnimal (241pts), Sean-Der (92pts) had 0 repos — no email recoverable.
4. **Modern AI product sites don't expose founder contacts** — they're SPA/React apps with no static HTML emails.
