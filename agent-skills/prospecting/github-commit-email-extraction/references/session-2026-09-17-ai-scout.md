# AI Scout Session — September 17, 2026

## Context
User requested AI leads via Reddit, Twitter, YouTube, Quora. All 4 platforms confirmed DEAD (re-verified). Switched to GitHub commit harvesting.

## Platform Verification (Confirmed Dead)
| Platform | Status | Detail |
|----------|--------|--------|
| Reddit | ❌ DEAD | 403 from API, old.reddit returns HTML not JSON |
| Twitter/X | ❌ DEAD | 401 without bearer token, login-walled |
| YouTube | ❌ DEAD | 0% real names from 1,094+ comments, about pages JS-walled |
| Quora | ❌ DEAD | Bot-protected, search backend returns nothing |
| HN Algolia story_text | ❌ DEAD | Empty for all AI posts (confirmed Sep 15+) |

## Working Method: GitHub Commit Extraction

### Execution
1. GitHub API topic search (5 queries, star range 50..2000) → 40 unique repos
2. `git clone --filter=blob:none --no-checkout --depth=50` per repo
3. `git log --all --format=%an|%ae` → 360 raw name|email pairs
4. Python filter pipeline (is_bad_email, is_good_name, REJECT_DOMAINS)
5. DB dedup via `people.emails` (indexed on lower(email)) → 91 net new
6. Post-insert cleanup → removed 20 garbage records → **71 final quality**

### Results
- **71 net-new AI prospects** inserted (IDs 290641483–290641573)
- 100% email coverage on new leads
- All tagged `source='ai-scout'`, tags `{ai,prompt-engineering}`, status `new`
- Total DB: 19,372 ai-scout people, 17,784 emails, 18,008 linked pairs

### High-Yield Repos (net-new leads)
1. mark3labs/mcp-go (9,114★) → 14 leads
2. jackMort/ChatGPT.nvim (3,998★) → 14 leads
3. vonzosten/awesome-LangGraph (4,780★) → 6 leads
4. TanStack/ai (3,117★) → 6 leads
5. numman-ali/opencode-openai-codex-auth (2,198★) → 6 leads

## Key Techniques Validated
1. **Post-insert quality cleanup**: After bulk insert, DELETE garbage records (own-agent, gov/edu domains, role accounts, name mismatches) in proper FK order: tasks → emails → people. See `scripts/quality-cleanup.py`
2. **Email-domain ratio scoring**: Personal domains (gmail/outlook/proton) score +3, corporate +4. Insert only top-scoring leads.
3. **Depth=50 clone**: Sweet spot for mature niches - matches depth 100 yield at ~50% time.

## Garbage Patterns Found (20 removed)
- Own-agent references: hermes.agent.2026@gmail.com, agent@openclaw.ai
- Gov/edu domains: dataprev.gov.br, tamu.edu, pku.edu.cn
- Role accounts: dev@stock-sdk.linkdiary.cn, gkatz@indeed.com, greg@timescale.com
- Name/email mismatches: yubing744@gmail.com (Owen Wu), mjxnarco@pku.edu.cn (Junxian Ma)
- Suspicious locals: reye20@gmail.com, opshsy@gmail.com, verossim.tv@gmail.com, eu@jonatassoares.com
- Plus-addresses: nigelrmarkey+github@gmail.com, npt.dc@outlook.com