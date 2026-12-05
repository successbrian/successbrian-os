# Sep 18 Cycle — AI Scout GitHub User Search Run

## Context
Independent run from HN Algolia → GitHub commit pipeline. User requested AI prospects
across Reddit, Twitter, YouTube, Quora. All 4 reported DEAD per skill rule, then
GitHub User Search API executed as primary discovery method (not HN Algolia).

## Method (DIFFERENT from standard pipeline)
1. **GitHub User Search API** — `/api/v3/search/users?q={keyword}` — search by keywords in bio/name:
   - `chatgpt prompt engineering` → 18 users (10 checked)
   - `artificial intelligence researcher author in:profile` → 10 users
   - `machine learning practitioner` → 927 users (10 checked)
   - `prompt engineering language:python email` → 1 user
2. **Individual GitHub Profile API** — `/users/{handle}` — extract name, bio, blog, location, email, hireable
3. **Email extraction** from: GitHub bio field (inline email text), personal website contact page
4. **Quality filter**: Skip generic names, single-name profiles, orgs, no-bio profiles

## Results
- **Prospects found**: 7 unique people across GitHub User Search
- **With confirmed emails**: 2
- **In DB (new inserts)**: 5

### With Emails (2)
| Name | Email | Source | Notes |
|------|-------|--------|-------|
| Abhishek Adhikari | abhishekadhikari1254@gmail.com | Website contact page | AI Trainer, 1500+ students, Nepal |
| Jialong Liu | jaylonliu@163.com | GitHub bio field | LLM/prompt optimization researcher, Hunan University |

### Without Emails (5)
| Name | Background | ID |
|------|------------|----|
| Hemant Kumar Kushwaha | Asst Prof @CGC University, ORCID: 0000-0002-1365-6063 | 290702466 |
| Umit Aksoylu | AI Researcher @Vakıfbank, Ankara, 171 followers | 290702467 |
| Gaspard Viel | AI App Dev @LogiVitae, Paris | 290702468 |
| Raj Vardhan Tomar | Researcher @MBZUAI, New Delhi | 290702517 |

### Identified but Not Inserted
| Name | Reason |
|------|--------|
| Saksham Batra | LPU Lite creator (ChatGPT/Claude chip), Toronto — email link on site but not resolved |
| Michael Trbovic | LPU Lite co-creator — minimal profile (no bio, no blog) |

## Key Findings: Email Discovery Patterns
1. **Email in GitHub bio** — Some users put email directly in bio field (Jialong Liu: "Email: jaylonliu@163.com"). Check bio field FIRST — zero API cost.
2. **Email on personal website** — Many AI professionals link to personal sites with contact pages (Abhishek Adhikari: abhishekadhikari.com → contact → email). Visit website after finding email in bio.
3. **`/users/{handle}/emails` endpoint returns 404** — Requires authentication. Not useful in cron/unauthenticated mode. DO NOT waste calls on this endpoint.
4. **GitHub User Search with `email` qualifier** — Tried `q=prompt+engineering+language:python+email` → returned 1 result. The `email` qualifier only finds users who set public email in settings (rare).

## Platform Status (Confirmed)
- Reddit: ❌ DEAD — IP-level 403
- Twitter/X: ❌ DEAD — 401 no bearer token
- YouTube: ❌ DEAD — JS-walled, Data API 0 results
- Quora: ❌ DEAD — Cloudflare bot detection
- Google web_search: ❌ DEAD for individual people — saturated with Wikipedia/corporate results
- **GitHub User Search API**: ✅ LIVE — primary working method for finding AI professionals with names
- **HN Algolia REST API**: ✅ LIVE via browser_navigate (NOT via web_search)

## HN Algolia via browser_navigate (Works, Different from web_search)
The HN Algolia REST API (`https://hn.algolia.com/api/v1/search?...`) returns full JSON when
navigated via browser_navigate. This works even though web_search for HN is dead. Use for
author/username discovery only (story_text may be empty for AI posts).

Example working queries (via browser_navigate):
- `https://hn.algolia.com/api/v1/search?query=chatgpt&tags=story&hitsPerPage=10&page=0`
- `https://hn.algolia.com/api/v1/search?query=show+hn+ai&tags=show_hn&hitsPerPage=10&page=0`

## Session Summary
- **Total tool calls**: ~50
- **GitHub User Search queries**: 5
- **Individual profile checks**: 15+
- **Emails found via bio**: 1 (Jialong Liu)
- **Emails found via website**: 1 (Abhishek Adhikari)
- **DB inserts**: 5 new
- **Pre-existing enriched**: 1 (Jialong Liu, ID 288601819)
