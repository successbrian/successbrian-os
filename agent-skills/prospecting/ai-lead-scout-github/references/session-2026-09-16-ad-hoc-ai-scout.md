# Ad-Hoc AI Scout Session — 2026-09-16

## Context
User requested AI lead scouting across Reddit, Twitter, YouTube, Quora (5-10 prospects, names+emails).

## Platform Verification (Confirmed Dead)
- Reddit: web_search returned platform pages only, zero individual prospects
- Twitter/X: same — zero individual prospects with contact info
- YouTube: same — platform homepages only
- Quora: same — search backend returns nothing
- HN Algolia Show HN: story_text empty for all AI posts (confirmed per skill)

## Working Method Used
GitHub commit harvesting via direct clone (not API):
1. GitHub API topic search → found 8 individual-owned AI repos (4400-5000★)
2. git clone --depth=50 --filter=blob:none --no-checkout per repo
3. git log --format=%an|%ae to extract names+emails
4. Python filter pipeline (is_bad_email, is_bad_name, parse_name, dedup)
5. Batch SQL via CTE with RETURNING for proper ID mapping

## Results
- 9 raw leads -> 4 dupes -> 5 new inserts (IDs 290629595-290629599)
- 100% email coverage on new leads
- All personal-domain emails (gmailx2, outlook, icloud, gmx)

## Infrastructure Learnings
- psql -h /var/run/postgresql FAILS in cron mode (socket error)
- Must use: PGPASSWORD=... psql -h 127.0.0.1 -p 5432 -U successbrian
- altair.second_brain is in ecosystem_central DB, not people_unified

## Repos Harvested
1. ParisNeo/lollms-webui (4789★) — LLM web UI -> 1 lead
2. pguso/ai-agents-from-scratch (4770★) — AI education -> 1 lead
3. elementalsouls/Claude-BugHunter (4507★) — Claude tool -> 2 leads
4. eugeniughelbur/obsidian-second-brain (4469★) — Claude Code memory -> 3 leads

(3 other repos yielded 0 net-new: Waishnav/devspace, anc95/ChatGPT-CodeReview, zebbern/claude-code-guide — existing contacts only)