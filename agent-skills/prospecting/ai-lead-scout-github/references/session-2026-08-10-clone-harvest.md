# AI Scout — Aug 10/11 Direct Clone Session

## Method
GitHub API fully rate-limited at start (0/60). Pivoted to direct clone technique: `git clone --depth 50` across 15 high-star repos spanning all 3 topic rounds. Zero API usage.

## Results

| Metric | Count |
|--------|-------|
| Repos cloned | 15 |
| Leads harvested | 165 |
| Net-new inserted | 143 |
| Already existed | 22 (13% dupe) |
| Personal email domains | 70 (49%) |
| Total ai-scout in DB after | 975 |

## Per-Repo Yield

| Repo | Stars | Leads | Ecosystem |
|------|-------|-------|-----------|
| modelcontextprotocol/servers | 25K | 48 | MCP |
| Kilo-Org/kilocode | 26K | 20 | ChatGPT |
| meta-llama/llama | 65K | 20 | Llama |
| anthropics/anthropic-cookbook | 12K | 18 | Claude |
| BerriAI/litellm | 56K | 13 | LangChain |
| getcursor/cursor | 30K | 6 | Cursor |
| microsoft/autogen | 45K | 6 | Agentic |
| ollama/ollama | 130K | 4 | Ollama |
| milvus-io/milvus | 45K | 4 | LLM Tools |
| haifengl/smile | 6K | 3 | LLM Tools |
| langgenius/dify | 152K | 3 | LLM Tools |
| danny-avila/LibreChat | 41K | 3 | ChatGPT |
| langfuse/langfuse | 32K | 1 | LangChain |
| strukto-ai/mirage | 3K | 1 | LangChain |
| cline/cline | 35K | 2 | Cline |

## Skipped (Already in DB) — 22 leads

Asuka Minato, Yassin Kortam, Darien Kindlund, Krrish Dholakia, Danny Avila, Dustin Healy, Rayan Salhab, Steffen Schmitz, Valery Meleshkin, Mark Salpeter, Nikita Kabardin, Tobias Wochinger, Jesse Gross, Krish Garg, Shubham Shukla, Victor Dibia, Paweł Dąbrowski, Ben Constable, Alexey Pelykh, Tejas Dharani, Nicolas Suzor, Ikko Eltociear Ashimine

## Key Insight
- **MCP ecosystem is the single richest vein** — 48 leads from one repo (modelcontextprotocol/servers)
- **Direct clone outperformed API rounds** by 10-25x (165 vs 6-14 leads/cycle)
- **13% dupe rate** is excellent — DB at 975 is not yet saturated for AI niche
- **anthropic-cookbook contributors** are high-signal Claude specialists
- **API commit calls returned empty** when rate-limited — not errors, just empty responses. The script treated these as "no commits" repos. Detection: 3+ consecutive "no commits" = check rate limit.
