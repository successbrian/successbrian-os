# Sep 15, 2026 — AI Scout GitHub Clone Harvest

## Session Summary
All 4 requested platforms (Reddit, Twitter, YouTube, Quora) confirmed DEAD for individual AI leads. HN Algolia yields emails but CANNOT resolve names (HN User API about fields empty for >90% of users). Direct GitHub clone harvest is the only working method.

## Pipeline
1. HN Algolia API → 8 HN usernames with emails, 0 resolvable names
2. GitHub clone harvest (5 repos, depth-50 blob filter) → 38 raw leads → 26 pass filter → 8 DB dupes → 18 new inserts

## Repos Harvested
- eugeniughelbur/obsidian-second-brain (4375★, Claude/AI productivity)
- prest/prest (4615★, PostgreSQL/MCP-adjacent)
- NateBJones-Projects/OB1 (4597★, MCP project)
- infiniflow/infinity (4705★, RAG/database)
- alvinreal/awesome-opensource-ai (4702★, curated AI list)

## Quality Filter Results
- PASS (personal email): 18 leads
- REJECT (corporate email): 8
- REJECT (suspicious email): 3
- REJECT (business name as person): 1

## New Inserts (18 people, 18 emails)
IDs 290628190-290628207. Source: ai-scout, tags: ['ai','github-clone'].

## Key Lessons
1. HN Algolia is now EMAIL-ONLY — HN User API about fields are empty
2. GitHub clone harvest at depth-50 with blob filter remains highly productive
3. Moderate-star repos (4000-5000★) in adjacent niches are productive fresh sources
4. currval() vs nextval() bug caught before execution

## Verified DB State
- 18 new people inserted (all status='new')
- 8 additional leads confirmed as DB duplicates
- 0 conflicts on email insert