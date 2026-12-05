# AI Scout Session — Aug 10c (cron)

## Yield
- 18 raw leads from 67 repos across 11 topics (R1 + R2 only; R3 rate-limited)
- 16 net-new inserted (1 dupe email, 1 comma-in-name quality skip)
- DB IDs: 235257309–235257324

## Rate Limit
- R1 (ai-agent, llm+tools, langchain, chatgpt+prompts): 32 repos, 10 leads
- R2 (chatgpt+plugin, cursor+AI, mcp+server, agentic+ai, ollama+llm): 35 repos, 8 leads
- R3 (Claude+API, llama+finetune): clipped after 2 search attempts
- Total: ~55-60 API calls before rate limit

## New Pitfall Discovered
- **Comma-in-name**: "Josh C, UX Developer" — comma-delimited title passes the pipe `|` check. After pipe-stripping, the name still contains a comma. `parse_name()` split it into first="Josh", last="C, UX Developer". Added comma check to `is_bad_name()`.

## Topic Yield (Aug 10c)
| Topic | Repos | Leads | Net-New |
|-------|-------|-------|---------|
| agentic+ai | 7 | 4 | 4 |
| mcp+server | 6 | 3 | 3 |
| langchain | 8 | 3 | 3 |
| chatgpt+prompts | 8 | 2 | 2 |
| ai-agent | 8 | 2 | 1 |
| ollama+llm | 6 | 1 | 1 |
| llm+tools | 8 | 1 | 1 |
| cursor+AI | 8 | 1 | 1 |
| chatgpt+plugin | 8 | 1 | 0 (skipped — title in name) |

## Leads Inserted
| ID | Name | Email | Repo | Stars | Topic |
|----|------|-------|------|-------|-------|
| 235257309 | Jael Gu | mengjia.gu@zilliz.com | zilliztech/mcp-server-milvus | 239 | mcp |
| 235257310 | Muhammad Usama | muhammadusamahoyrr@gmail.com | zilliztech/mcp-server-milvus | 239 | mcp |
| 235257311 | Curtis Myzie | curtis.myzie@gmail.com | deepnoodle-ai/dive | 132 | agentic |
| 235257312 | Ray Chao | ray.chao@oao.tw | raychao-oao/pty-mcp | 15 | mcp |
| 235257313 | Colby Gilbert | colby@firmware.ai | frogbotai/frogbot | 3 | ai-agent |
| 235257314 | Drew Stone | drewstone329@gmail.com | tangle-network/agent-runtime | 3 | agentic |
| 235257315 | Jonathan Sagir | theceo@eduba.io | jsagir/mindrian-os-plugin | 2 | chatgpt |
| 235257316 | Thomas Powers | manehorizons@gmail.com | thomas-powers-jr/cadence | 2 | agentic |
| 235257317 | Ayush Singh Tomar | kushaltomar500@gmail.com | ayush-s-tomar/intellect-docs-ai | 1 | langchain |
| 235257318 | Alex Myodov | amyodov@gmail.com | amyodov/yet-another-agentic-chat | 1 | agentic |
| 235257319 | Joe Huss | detain@interserver.net | sugarcraft/sugar-crush | 1 | ollama |
| 235257320 | Stephen Li | stephen@aotu.ai | aotuai/structured-vibe-coding | 0 | llm |
| 235257321 | Farhan Khan | yasirkhan443296@gmail.com | yasirkhan443296-hub/ScamShield-AI-RAG | 0 | langchain |
| 235257322 | Baradi Saanvi Reddy | baradisaanvireddy2003@gmail.com | saanvireddy/ai-ready-lakehouse | 0 | langchain |
| 235257323 | Quang Nguyen | nxq@princi.ai | princi-ai/princi-plugin | 0 | chatgpt |
| 235257324 | David Schmidt | dave@zdelta.dev | dave-schmidt-dev/gradus | 0 | cursor |
