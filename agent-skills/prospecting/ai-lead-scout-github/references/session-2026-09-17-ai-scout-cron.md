# Sep 17 AI Scout Run — Platform Verification + GitHub Harvest

## Session Summary
User requested AI prospects from Reddit, Twitter, YouTube, Quora. **All four platforms verified DEAD** for individual AI leads with contact info (re-confirmed from Aug 11 R22, Sep 6, Sep 8, Sep 15). Switched to GitHub commit harvesting + HN Algolia.

## Results
- **9 leads found** (7 unique after dedup, 3 already in DB)
- **6 new DB inserts** (people + emails linked via batch SQL)
- **1 filtered:** Claudio Ferreira Filho @ dataprev.gov.br (gov domain, skipped)
- **3 duplicates:** Mallamaci Benito, Pere Martra, Dmitrii Korotovskii (already in DB)

### New Leads Inserted
| Name | Email | Source Signal |
|------|-------|--------------|
| Kedar Dabhadkar | kedar.dabhadkar@gmail.com | vonzosten/awesome-LangGraph (18K star) |
| Pat Walls | patrickswalls@gmail.com | vonzosten/awesome-LangGraph |
| Ira Bodnar | irina.buht12@gmail.com | irinabuht12-oss/google-meta-ads-ga4-mcp |
| Sebastian Lyng Johansen | sebastian@lyngjohansen.com | ravitemer/mcphub.nvim (AI MCP/Neovim) |
| Sage Schmidt | sage.cookinghelp@gmail.com | HN Show HN AI recipe assistant |
| Joe Njengah | joe@njengah.com | Njengah/claude-code-cheat-sheet (1.9K star) |

## Queries That Worked

### GitHub API Topic Search (individual-user repos only)
- topic:ai-agent stars:50..2000 → 10 repos
- topic:langchain stars:50..2000 → 10 repos
- topic:mcp-server stars:50..2000 → 10 repos
- topic:claude-api stars:50..2000 → 8 repos
- topic:agentic+ai stars:50..1000 → 10 repos (mostly orgs)

### HN Algolia Show HN Search
- Show HN AI chatgpt claude email → 0 email leads from story_text (confirmed empty)
- AI builder founder contact → 10 posts, 0 emails in text (about field empty)
- prompt engineering email me at → 0 leads from story_text
- HN Algolia usable for: author usernames + post titles only

## Key Findings
1. HN Algolia story_text IS EMPTY (Sep 15+ confirmed Sep 17) — cannot extract emails. Use HN Algolia only for username discovery then resolve via GitHub commits.
2. GitHub topic search with star range 50..2000 + individual-user filter yields fresh leads in AI-adjacent niches (MCP, LangGraph, Claude tools).
3. Gov/edu domains need manual review — @dataprev.gov.br filtered correctly.

## DB State
- Total ai-scout people: 19,201 | emails: 17,613
- Session insert IDs: 290629003–290629008
