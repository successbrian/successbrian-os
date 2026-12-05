# AI Scout — R22 Session (Aug 11, 2026)

## Method
Direct clone harvest of 11 repos across 4 GitHub API search topics.

## Repos Harvested

| Repo | Stars | Raw | Net-New | Notes |
|------|-------|-----|---------|-------|
| ansvisor/ansvisor | 74★ | 3 | 3 | AI visibility platform — fresh, untouched |
| headroomlabs-ai/headroom | 65,971★ | 8 | 2 | LLM compression project — massive, mostly harvested |
| sammcj/mcp-devtools | 157★ | 1 | 1 | MCP server ecosystem |
| shariqriazz/google-ai-search-mcp | 6★ | 1 | 1 | MCP for Google AI search |
| dcostenco/prism-coder | 155★ | 2 | 0 | All dupes |
| dcellison/kai | 35★ | 1 | 0 | Dupe |
| qlan-ro/mainframe | 43★ | 1 | 0 | Dupe |
| gfargo/coco | 13★ | 1 | 0 | Dupe |
| Kewal-Yaduvanshi/GPT-Image-2-Flow-Workbench | 89★ | 0 | 0 | Bot-filtered |
| LeandroPG19/cuba-memorys | 26★ | 0 | 0 | Single author, bot-filtered |
| linny006/llm-agents-radar | 8★ | 0 | 0 | Bot-filtered |
| BELYAGOUBIABDELILAH/open-prompt-library | 3★ | 0 | 0 | Single author |
| **TOTAL** | | **31 raw** | **7 net-new** | **75% dupe** |

## Leads Inserted (DB IDs: 235758804–235758810)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 235758804 | Gökhan Geyik | gokhan.geyik89@gmail.com | ansvisor/ansvisor |
| 235758805 | Maqbool Ahmed | xmac484@gmail.com | ansvisor/ansvisor |
| 235758806 | Adarsh Mishra | adarsh.mishradu0001@gmail.com | ansvisor/ansvisor |
| 235758807 | Dayna Blackwell | dayna@blackwell-systems.com | sammcj/mcp-devtools |
| 235758808 | Shariq Riaz | ishariqriaz@gmail.com | shariqriazz/google-ai-search-mcp |
| 235758809 | Radhakrishnan Pachyappan | gingeekrishna@gmail.com | headroomlabs-ai/headroom |
| 235758810 | Sudhindra Desai | connect.sudhindra@gmail.com | headroomlabs-ai/headroom |

## Filtering Issues Found

1. **All-lowercase names**: "baradi saanvi reddy" passed ALL_CAPS check (only catches >50% uppercase). Fixed: added lowercase detection to `is_bad_name()`.
2. **Comma-suffixed names**: "Josh C, UX Developer" confirmed caught by existing comma check.
3. **Company email**: mengjia.gu@zilliz.com — zilliz.com is a company domain. Manually filtered.

## Other Sources Tested (All Dead)

| Source | Attempt | Result |
|--------|---------|--------|
| YouTube | Direct curl to 5 AI creator about pages (@JeffSu, @daveebbelaar, @promptengineering, @AllAboutAI, @matthew_berman, @ai-explained-) | 0 usable emails. kbfseo@gmail.com from AllAboutAI is a generic SEO email, not personal. |
| Substack | Direct curl to 4 known AI Substack about pages (promptengineering, rileynoodle, oneusefulthing, aisupremacy) | 0 emails — all JS-rendered |
| Blog | Direct curl to lilianweng.github.io/about/ | 0 emails |
| web_search | "prompt engineer" + Substack/contact/email queries | 0 results — platform pages only |

## Takeaways
- 75% dupe rate continues the saturation trend
- ansvisor/ansvisor is a new untapped repo — AI visibility tools niche
- All sources except GitHub clone harvest remain dead
- No edge in trying Substack/YouTube again — confirmed dead
