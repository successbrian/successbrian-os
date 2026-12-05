# AI Scout Ad-Hoc Session — 2026-09-16

## Context
User requested AI lead scouting across Reddit, Twitter, YouTube, Quora (5-10 prospects, names+emails).

## Platform Verification (Confirmed Dead)
- Reddit: web_search returned platform pages only, zero individual prospects (login wall, JSON API 302→HTML)
- Twitter/X: same — zero individual prospects with contact info (login required, 401)
- YouTube: same — platform homepages only; Data API returned 0 leads for 7 AI terms this session
- Quora: search backend returns nothing
- HN Algolia Show HN: story_text empty for all AI posts (confirmed per skill)

## Working Method Used
GitHub commit harvesting via GitHub API topic search + direct clone:
1. GitHub API topic search → 41 fresh repos (agentic+ai, llm+tool, langchain, rag+ai, chatgpt+plugin, claude+tool, gemini+tool, prompt+engineer, embeddings+openai) with star filter 30-8000, language filter, org skip-list
2. git clone --depth=50 --filter=blob:none --no-checkout per repo
3. git log --all --format=%an|%ae to extract names+emails
4. Python filter pipeline (is_bad_email, is_good_name, REJECT_DOMAINS)
5. Batch SQL via CTE with RETURNING for proper ID mapping

## Results
- 41 repos scanned → 63 raw leads → 45 qualified → 12 inserted (IDs 290636214–290636225)
- 10/12 personal-domain emails (gmail x6, outlook x1, icloud x1, personal domains x2), 2 edu/corp
- 0 DB dupes, 0 garbage inserts
- Top repo: mark3labs/mcp-go (9114★) → 14 leads from single repo

## Repos Harvested (produced net-new leads)
1. mark3labs/mcp-go (9114★) — MCP server → 14 leads
2. mufeedvh/code2prompt (7656★) — AI education → 3 leads
3. NeoVertex1/SuperPrompt (6432★) — prompt engineering → 4 leads
4. darrenhinde/OpenAgentsControl (4858★) — AI agents → 3 leads
5. xingkongliang/skills-manager (4780★) — AI skills → 2 leads
6. IvanMurzak/Unity-MCP (4278★) — Unity MCP → 3 leads
7. jackMort/ChatGPT.nvim (3998★) — ChatGPT editor → 14 leads
8. oxylabs/oxylabs-ai-studio-py (3394★) — AI data → 3 leads
9. TanStack/ai (3117★) — AI SDK → 6 leads
10. OpenBMB/BMTools (2773★) — LLM tools → 3 leads
11. numman-ali/opencode-openai-codex-auth (2198★) — auth → 6 leads
12. LlmKira/Openaibot (1969★) — chatbot → 1 lead

## Infrastructure Learnings
- CTE insert pattern confirmed working with psql `-q` flag (quiet mode prevents INSERT tag pollution of stdout)
- Personal-domain email correlation ≥30% is the correct threshold (≥50% rejects combined-name emails like samueljosemolero@tamu.edu)
- Trust parsed git author names over email local-part matching when display names are partial
- All four user-requested platforms (Reddit/Twitter/YouTube/Quora) remain dead; GitHub is sole working source
