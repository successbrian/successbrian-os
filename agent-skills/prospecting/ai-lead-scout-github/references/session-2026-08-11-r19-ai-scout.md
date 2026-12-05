# AI Scout — Session Aug 11 R19 (Cron)

**Method:** Direct clone + git log at --depth=50. 10 fresh repos, zero overlap with prior clone harvest (Aug 10) or API R18.
**Yield:** 43 raw → 30 net-new (30% dupe rate)
**DB IDs:** 235606703–235606732
**Total AI-scout in DB after:** 1,048

## Repos Cloned

| Repo | Stars | Topic | Raw | Net-New | Notes |
|------|-------|-------|-----|---------|-------|
| **taylorwilsdon/google_workspace_mcp** | 3,000 | claude | 22 | 20 | 🥇 MVP — Claude + Google Workspace intersection, rich OSS contributor pool |
| **mastra-ai/mastra** | 27,103 | llm-agent | 11 | 11 | TypeScript agent framework, all personal gmails |
| **omnigent-ai/omnigent** | 8,529 | llm-agent | 9 | 9 | Agent meta-harness, 3 Databricks engineers |
| dwgx/WindsurfAPI | 2,930 | gemini | 1 | 1 | Only Wojtek Jurkowlaniec qualified |
| ndycode/oc-codex-multi-auth | 168 | chatgpt | 1 | 1 | Small team, Neil Daquioag |
| devoxx/DevoxxGenieIDEAPlugin | 671 | chatgpt | 1 | 0 | Stephan Janssen — dupe |
| artokun/comfyui-mcp | 553 | ai-agent | 0 | 0 | Bot-filtered authors only |
| papersgpt/papersgpt-for-zotero | 2,586 | chatgpt | 0 | 0 | Bot-filtered authors only |
| yym68686/uni-api | 1,250 | gemini | 0 | 0 | Bot-filtered authors only |
| AgustiPuigserver/opus-prompt-architect | 155 | claude | 0 | 0 | Single-author bot |

## Dupes (13)

Stephan Janssen, Ryan Hansen, Jamie Nichols, Tyler Barnes, Daniel Lok, Yuan Tang, Dhruv Gupta, Zeyi (Rice) Fan, Taylor Wilsdon, Bill Wilson, Andrew Martin, Jon Watson, Justin Reed — all had prior DB entries from blog-scout or earlier AI-scout sessions.

## Notable Observations

- **google_workspace_mcp is an exceptional find** — 20 net-new from a single repo at --depth=50. The Claude/Google Workspace intersection is nearly untouched. Re-scan at --depth=200 could yield 40+ more.
- **30% dupe rate** is well below the 40-55% historical average. Fresh repo selection strategy paid off.
- **mastra-ai/mastra** (27K★) was completely untouched — no prior harvests, no cross-repo contamination.
- **3 repos returned zero** due to bot-filtered or single-author contributors. artokun/comfyui-mcp, papersgpt/papersgpt-for-zotero, and yym68686/uni-api had commit authors that all hit the BAD_NAME_TOKENS or BAD_EMAIL filters.
- **DB crossed 1,000** — now at 1,048 total AI-scout leads.
- Topic diversity: 30 leads span claude (20), llm-agent (20), gemini (1), chatgpt (1).
