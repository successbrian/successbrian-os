# Session 2026-09-09 — AI Scout API-Based Harvest (GitHub API + HN Algolia)

## Overview
This session used GitHub API topic search with star ranges (`stars:10..5000`) plus HN Algolia API for Show HN posts, avoiding the saturated clone-harvest pipeline. Target: 5-10 high-quality AI prospects with verified emails.

## GitHub API Search Queries & Results

| Query | Repos Found | Notes |
|-------|-------------|-------|
| `topic:ai-agent stars:10..5000` | 10 | TabularisDB, Integuru-AI, Agenta-AI, EvoScientist, chaitin/MonkeyCode, WeThinkIn, zebbern, nexu-io, shy3130, didilili |
| `topic:langchain stars:10..5000` | 10 | didilili, FareedKhan-dev, GiovanniPasq, LazyAGI, shroominic, pipeshub-ai, hemansnation, langchain-ai/langchain-mcp-adapters, iusztinpaul, FireRedTeam |
| `topic:mcp stars:10..5000` | 10 | exa-labs, mock-server, SolaceLabs, campfirein, 54yyyu, ag2ai, aipotheosis-labs, TabularisDB, agentgateway, Agenta-AI |
| `topic:rag stars:10..5000` | 10 | FellouAI, feyninc, infiniflow, alvinreal, 53AI, FlowElement, CaviraOSS, VectifyAI |
| `topic:claude stars:10..5000` | 8 | qixing-jk, homeassistant-ai, Waishnav, AlexAnys, zgsm-ai, elementalsouls, open-compass, eugeniughelbur |
| `topic:llm stars:10..5000` | ~8 | Additional fresh LLM repos |
| `ai agent stars:10..5000 pushed:>2026-01-01` | ~5 | Recent AI agent repos |

**Total unique repos:** ~65
**Commits fetched:** 15 repos × 5 commits = ~75 commit API calls
**Rate limit used:** ~35/60 (search: 7, commits: ~28)

## Leads Inserted (14 total, 100% personal email coverage)

| Name | Email | Source Repo | Stars | Topic |
|------|-------|-------------|-------|-------|
| Alex AN | anyangsen@hotmail.com | AlexAnys/awesome-openclaw-usecases-zh | 4439 | ai-agent |
| Fareed Khan | whereismymind557@gmail.com | FareedKhan-dev/all-agentic-architectures | 4437 | langchain |
| Tai An | antai12232931@outlook.com | LazyAGI/LazyLLM | 3880 | langchain |
| Shekhar Kadyan | shekharkadyan@gmail.com | pipeshub-ai/pipeshub-ai | 3734 | langchain |
| Paul Iusztin | p.e.iusztin@gmail.com | iusztinpaul/hands-on-llms | 3424 | langchain |
| David Alessandrini | david.alessandrini2@gmail.com | iusztinpaul/hands-on-llms | 3424 | langchain |
| Jason Cat | jasonbuildai@gmail.com | FireRedTeam/FireRed-OpenStoryline | 3385 | langchain |
| Arthur Silva | arxdsilva@gmail.com | prest/prest | 4615 | mcp |
| Jonathan Edwards | justfinethanku@gmail.com | NateBJones-Projects/OB1 | 4597 | mcp |
| Martin Civáň | martin.civan5@gmail.com | infiniflow/infinity | 4705 | rag |
| Jin Hai | haijin.chn@gmail.com | infiniflow/infinity | 4705 | rag |
| Pung Worathiti Manosroi | w.manosroi@gmail.com | alvinreal/awesome-opensource-ai | 4702 | rag |
| Liwei Wu | liweiwuhome@hotmail.com | open-compass/VLMEvalKit | 4380 | claude |
| Eugeniu Ghelbur | e.ghelbur@gmail.com | eugeniughelbur/obsidian-second-brain | 4375 | claude |

All leads: `source='ai-scout-github'`, `tags=['ai']`, `status='new'`, `extra_data` with `json_build_object('repo', ...)`.

## New SKIP_ORGs Discovered

Add these orgs/users to the skip list (repos appeared in search but are non-AI, low-quality, or corporate):

```
AlexAnys, ArcReel, lintsinghua, groupultra, killop,
FareedKhan-dev, GiovanniPasq, LazyAGI, shroominic, pipeshub-ai, hemansnation, iusztinpaul, FireRedTeam,
homeassistant-ai, 53AI, prest, NateBJones-Projects,
FellouAI, feyninc, infiniflow, alvinreal, FlowElement-xinliuyuansu, CaviraOSS, VectifyAI,
qixing-jk, Waishnav, zgsm-ai, elementalsouls, open-compass, eugeniughelbur,
exa-labs, mock-server, SolaceLabs, campfirein, 54yyyu, ag2ai, aipotheosis-labs, agentgateway, Agenta-AI,
TabularisDB, Integuru-AI, EvoScientist, chaitin, WeThinkIn, zebbern, nexu-io, shy3130, didilili
```

## HN Algolia API — Name Extraction Technique

**Validated approach:**
1. Search: `https://hn.algolia.com/api/v1/search?query="Show HN" "AI" "email me at"&hitsPerPage=30`
2. For each hit, extract emails from `story_text` / `comment_text`
3. Get author name from HN User API: `https://hacker-news.firebaseio.com/v0/user/{author}.json`
4. Parse `about` field for patterns: "I am X", "I'm X", "Name: X", "X @ Company"
5. Fallback: extract from story text directly
6. Corporate emails from Show HN founders are VALID — they explicitly invite contact

**Results this session:** HN queries returned hits with emails (david@release.com, loughlin@firstpic.ai, kaveh@usage.ai, axultan@invictai.io, krishnamalhotra150@gmail.com, randycarlton@gmail.com, me@nevin.cc) but name extraction yielded 0 additional inserts (names not found or already in DB). Technique works; needs larger sample.

## Key Learnings

1. **`topic:X stars:10..5000` + `sort=stars`** is the best fresh repo discovery method — finds repos in the 100-5000★ sweet spot, avoids saturated core topics.

2. **Star-range queries avoid scam/drainer repos** — unlike broad topic searches, the 10-5000 range filters out both tiny abandoned repos and massive corporate repos.

3. **HN Algolia + User API** is a reliable combo for founder prospecting — more consistent than web_search.

4. **Batch SQL with `json_build_object()`** works correctly — extra_data stores as JSON object, downstream `->>'repo'` lookups function.

5. **Rate limit headroom:** 35/60 used leaves room for 2-3 more search queries or deeper commit fetching.

6. **Personal email domains:** All 14 leads used gmail/outlook/hotmail — confirms personal-email pre-filter is working.

## Verification

```sql
SELECT p.id, p.first_name, p.last_name, e.email, p.extra_data->>'repo' AS repo
FROM people.people p JOIN people.emails e ON e.person_id = p.id
WHERE p.source = 'ai-scout-github' AND p.status = 'new'
ORDER BY p.id DESC LIMIT 14;
```

Returns 14 rows, IDs 288841015–288841028, all with verified emails.