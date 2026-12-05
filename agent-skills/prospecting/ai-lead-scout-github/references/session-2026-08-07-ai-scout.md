# AI Scout Session — Aug 7, 2026

## Pipeline
- Round 1: ai-agent (8), llm+tools (8), prompt-engineering (8) → 22 unique repos → 6 raw leads
- Round 2: langchain (6), chatgpt (6) → 12 repos → 3 raw leads (1 dupe, 2 net-new)

## Results
| Name | Email | Repo | Stars | Disposition |
|------|-------|------|-------|-------------|
| Clay Good | hi@claygood.com | clay-good/agent-replay | 11★ | Existing (id=203977609), email added |
| Franck Ollivier | franck.olv@gmail.com | franckolv-dev/ElyAgent | 4★ | NEW |
| Redza Halim | r3dz4r@gmail.com | r3dz4r/datapulse-my | 0★ | NEW |
| Geoff Rich | geoff.rich@gmail.com | mrgeoffrich/FreeCADClaude | 0★ | NEW |
| Faruk Tahsin ARIK | faruk.tahsin@marun.edu.tr | Faruktahsin/AI-Engineering-Toolkit | 1★ | NEW |
| Vaibhav Saran | vaibhavsaran8@gmail.com | VaibhavSaran/Stock-Pilot-AI | 0★ | NEW |

## Filtered Out
| Entry | Reason |
|-------|--------|
| GitHub Actions <actions@github.com> | Bot — name "GitHub Actions" (space) slipped past hyphen-only blocklist. Fixed in SKILL.md. |
| ally agent <ally@agent.dev> | Project account — domain mirrors surname, company email pattern. |

## Notable Repos Scanned (by stars)
1. cobusgreyling/loop-engineering (9965★) — no usable leads
2. superiorlu/AITreasureBox (848★) — only bot emails
3. BerriAI/litellm (55839★) — big org, skipped
4. rlaope/oh-my-hermes (704★) — no usable leads

## Filter Gaps Fixed
- Added `'github actions'` (space variant) to is_bad_name blocklist
- Added pitfall: `@github.com` emails from service accounts, domain-matches-surname project accounts
