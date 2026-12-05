# R27 AI Scout — Aug 12, 2026

## Summary
- **9 repos searched via API** across 6 niches (agentic, llm-agent, ai-memory, langchain, gemini, mcp)
- **4 repos produced leads**, 5 zero-yield (56% zero-yield rate)
- **19 raw authors → 16 net-new** (16% attrition: 1 email dupe + 2 name collisions)
- **100% email coverage** (commit emails)
- **DB IDs**: 236002642–236002659
- **Total AI-scout DB**: 1,151 (1,135 + 16)

## Top Producers

| Repo | Stars | Leads | Niche | Notes |
|------|-------|-------|-------|-------|
| **kirodotdev/KiroCrew** | 2,723★ | 7 | LLM Agent | Strong contributor pool, 3 Amazon engineers |
| **flyteorg/flyte** | 7,197★ | 6 | Agentic/MLOps | NEW niche: MLOps orchestration contributors = AI-adjacent |
| **xorbitsai/xagent** | 281★ | 2 | Gemini | Creator Chris Qin (qinxuye) + 1 contributor |
| **aartiq/servicenow-mcp** | 235★ | 1 | MCP | Solo dev but real email |

## Zero-Yield Repos (5 of 9)
All single-author or bot-filtered:
- `memohai/Memoh` (2052★) — 0 authors after filters
- `im4codes/imcodes` (1015★) — 0 authors
- `Pinvou/pinvou-agent` (659★) — 0 authors
- `shibing624/agentica` (345★) — 0 authors
- `Cellium-Project/Cellium-Agent` (237★) — 0 authors

## Quality Highlights
- **3 Amazon engineers**: Ruben Cuevas Menendez, Bolin Chen, Sebastian Sun — enterprise AI developers
- **Kevin Su @apache.org** — Apache contributor, MLOps engineer
- **Haytham Abuelfutuh** — flyte core contributor with personal domain (haytham@afutuh.com)
- **Chris Qin** — creator of xorbitsai/xagent (Gemini ecosystem tooling)
- All emails personal (gmail/vanity), 100% contactable

## Name Cleaning: Parenthetical Middle Names
Two leads had parenthetical middle names in git author fields:
- "David (Ti-Wei) Lin" → cleaned to first="David", last="Lin"
- "Sebastian (Yu) Sun" → cleaned to first="Sebastian", last="Sun"

Pattern: after `parse_name()`, if `last` starts with `(`, strip the parenthetical and join the remaining parts. These pass the standard `is_bad_name()` filter because parentheses aren't in BAD_NAME_TOKENS and the parts are >2 chars.

## Dupe/Name Collision Handling
- **Anas Khan** (anxkhn28@gmail.com) — confirmed dupe: both email AND name matched existing DB record (id 234961512)
- **Nicholas Bowers** (nicholas.ryan.bowers@gmail.com) — name matched 9 existing records (no email match), skipped to avoid false merge
- **Di Wu** (diwu.tech@gmail.com) — name matched 15 existing records (common Chinese name), skipped

## Key Takeaway: MLOps/Orchestration Is a Productive Adjacent Niche
`flyteorg/flyte` (7,197★) produced 6 net-new leads from a single clone at depth 50. Flyte is an MLOps orchestration platform — its contributors are engineers building AI infrastructure, not direct AI-agent developers. This is a new adjacent-niche pattern: **MLOps/orchestration repos attract AI-adjacent engineers who are prime prospects but haven't been harvested by standard AI topics** (langchain, llm+tools, chatgpt, etc.). Recommend adding `mlops`, `orchestration`, and `workflow` as rotation topics.
