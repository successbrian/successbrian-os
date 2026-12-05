# HN Algolia AI Scout Query Bank

Proven queries for discovering AI/LLM Show HN founders as ai-scout pipeline inputs.
Run via `urllib` inside a Python script (write_file to /tmp, then terminal), NOT curl|python3.

## Queries (10) → 142 unique authors

"AI ChatGPT", "prompt engineering AI", "generative AI", "Claude AI", "Gemini AI", "LLM app", "AI agent", "open source AI", "AI startup", "AI creator"

## Pipeline Flow

HN Algolia authors -> GitHub search/commits?q=author:{handle} -> filter -> DB insert
Hit rate: ~29% (12 prospects from 41 checked Sep 17 2026)

## Quality Filters

- Reject: service@, no-reply, @qq.com, @163.com, @github.io
- Reject: all-caps names (HN handle e.g. DEBRIS APRON)
- Reject: users.noreply, *.github.com, *.gitlab.com
- Reject: role prefixes (webmaster, admin, info, contact, support, team)
- Dedup by lower(email) on people.emails BEFORE insert

## Reference Results

142 unique HN authors, 41 GitHub checks, 12 raw prospects, 6 NEW DB inserts, 4 rejected.