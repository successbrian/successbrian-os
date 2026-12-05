# Session 2026-09-08 — AI Scout Cron Run (Adjacent-Niche Clone Harvest)

## Summary
Ran clone-harvest.py against 25 adjacent-niche AI repos (MCP SDKs, browser-agent, agent frameworks, LLM serving, RAG, education). Harvested 390 leads, 387 dupes (99.2%), 3 net-new inserted.

## Results
| Repo | Stars | Topic | Raw Authors | Net-New |
|------|-------|-------|-------------|---------|
| modelcontextprotocol/python-sdk | 8500 | mcp | 3 | 0 |
| modelcontextprotocol/typescript-sdk | 6200 | mcp | 2 | 0 |
| modelcontextprotocol/go-sdk | 4100 | mcp | 7 | 0 |
| modelcontextprotocol/java-sdk | 3800 | mcp | 14 | 0 |
| modelcontextprotocol/swift-sdk | 1200 | mcp | 11 | 0 |
| browser-use/browser-use | 80000 | browser-agent | 119 | 1 |
| Skyvern-AI/skyvern | 11000 | browser-agent | 4 | 0 |
| browserbasehq/stagehand | 9500 | browser-agent | FAILED (auth-gated) | — |
| pydantic-ai/pydantic-ai | 15000 | agent-framework | FAILED (git lock) | — |
| crewAIInc/crewAI | 32000 | agent-framework | 9 | 0 |
| letta-ai/letta | 16000 | agent-framework | 11 | 0 |
| mem0ai/mem0 | 30000 | agent-memory | 18 | 0 |
| vllm-project/vllm | 22000 | llm-serving | 30 | 0 |
| unslothai/unsloth | 22000 | llm-serving | 12 | 2 |
| EleutherAI/lm-evaluation-harness | 8500 | llm-eval | 20 | 0 |
| deepset-ai/haystack | 22000 | rag | 11 | 0 |
| run-llama/llama_index | 22000 | rag | 16 | 0 |
| karpathy/llm.c | 9500 | llm-education | 34 | 0 |
| karpathy/llama2.c | 12000 | llm-education | 50 | 0 |
| karpathy/minbpe | 4200 | llm-education | 7 | 0 |
| karpathy/build-nanogpt | 6800 | llm-education | 1 | 0 |
| karpathy/nn-zero-to-hero | 3200 | llm-education | 2 | 0 |
| LAION-AI/Open-Assistant | 40000 | llm-education | 12 | 0 |
| ggerganov/ggml | 18000 | llm-serving | 24 | 0 |

**Total:** 390 raw → 3 net-new (0.8% yield)

## Inserted Leads
1. **Nilay Yadav** <nilayyadav10@gmail.com> — unslothai/unsloth (llm-serving)
2. **Chaitanya Laxman** <chaitanyalaxman118@gmail.com> — unslothai/unsloth (llm-serving)
3. **Ameya Muktewar** <ameyamuktewargithub@gmail.com> — browser-use/browser-use (browser-agent)

## Key Observations
1. **Auth-gated repos persist**: browserbasehq/stagehand still returns "could not read Username" from this environment. Add to skip list.
2. **Git lock conflicts**: pydantic-ai/pydantic-ai failed with shallow.lock conflict — another process was accessing the clone dir. Retry on next cycle.
3. **99.2% dupe rate**: Confirms ai-scout pool (~16K leads) is mature. Adjacent niches are the frontier; core topics saturated.
4. **unslothai/unsloth still productive**: 2 net-new from a repo harvested in R84 (Aug 29) and R90 (Sep 1). Long tail of personal-email contributors.
5. **browser-use/browser-use long tail**: 1 net-new from 119 authors. Still yielding after multiple harvests.
6. **MCP SDKs fully saturated**: All 5 SDKs yielded 0 net-new — all contributors already in DB from R82/R83 harvests.
7. **SQL generation pattern validated**: File-based IN clause query + batch SQL with nextval/currval in single transaction worked correctly. Extra_data stores as JSON object (json_build_object equivalent via `::jsonb` cast).

## Action Items
- Add browserbasehq/stagehand to auth-gated skip list in clone-harvest.py
- Retry pydantic-ai/pydantic-ai on next cycle (git lock was transient)
- Consider deeper re-mine (depth 1000) for unslothai/unsloth and browser-use/browser-use given continued yield
- Monitor LAION-AI/Open-Assistant and ggerganov/ggml — both yielded 0 this cycle but have large contributor pools