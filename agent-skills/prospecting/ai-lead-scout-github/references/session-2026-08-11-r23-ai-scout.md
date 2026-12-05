# R23 AI Scout — Aug 11, 2026

## Method
Direct clone harvest of 12 fresh repos across 7 topics. 0% API usage — API search is dead for AI niche.

## Yield: 12 raw, 12 net-new (0% dupe)

DB IDs: 235817501–235817512. Total AI-scout DB: 1,086.

## Top Performers

| Repo | Stars | Topic | Leads |
|------|-------|-------|-------|
| api7/aisix | 97★ | gemini+api | 3 |
| Ikalus1988/MisakaNet | 389★ | llm+tools | 3 |
| samvallad33/vestige | 602★ | mcp+memory | 2 |
| kimtth/azure-openai-llm-notes | 407★ | llm+rag | 2 |
| davekilleen/Dex | 464★ | ai-agent | 1 |
| hanyeol/model-compose | 76★ | mcp+rag | 1 |
| zycaskevin/Vault-Agent-Memory | 47★ | mcp+memory | 1 |

## Zero-Yield Repos (5 of 12)

| Repo | Stars | Topic | Why |
|------|-------|-------|-----|
| dwgx/WindsurfAPI | 2,931★ | cursor+ai | All authors bot-filtered or already harvested |
| MIKOTOKAWAII25/local-ai-code-assistant | 157★ | claude | Single-author, bot-filtered |
| dhapat3927/mcp-edd-analytics-vantage | 151★ | mcp | Single-author, bot-filtered |
| nexus-research-lab/nexus | 140★ | agentic | Single-author, bot-filtered |
| artokun/comfyui-mcp-panel | 78★ | mcp+comfyui | Same owner as R19 comfyui-mcp (already harvested) |

## All Leads

| # | Name | Email | Repo | Stars |
|---|------|-------|------|-------|
| 1 | Sam Valladares | liverpool1.fan10@gmail.com | samvallad33/vestige | 602★ |
| 2 | Michael Kurras | michael.kurras@wuestpartner.com | samvallad33/vestige | 602★ |
| 3 | Chris Jackson | chrisjacksonatwork@gmail.com | davekilleen/Dex | 464★ |
| 4 | Pranav Dhoolia | pranav@dhoolia.com | kimtth/azure-openai-llm-notes | 407★ |
| 5 | Kenji Saito | nhucuong195@gmail.com | kimtth/azure-openai-llm-notes | 407★ |
| 6 | Yunare Maia | yunare@gmail.com | Ikalus1988/MisakaNet | 389★ |
| 7 | Brok Malkotsis | brok@malkotsis.com | Ikalus1988/MisakaNet | 389★ |
| 8 | YuanSheng Wang | membphis@gmail.com | api7/aisix | 97★ |
| 9 | Ming Wen | moonbingbing@gmail.com | api7/aisix | 97★ |
| 10 | Traky Deng | trakydeng@gmail.com | api7/aisix | 97★ |
| 11 | Hanyeol Cho | hanyeol.cho@gmail.com | hanyeol/model-compose | 76★ |
| 12 | Arthur Liao | zycaskevin@gmail.com | zycaskevin/Vault-Agent-Memory | 47★ |

## Quality Notes
- **High quality** (name matches email): Michael Kurras, Pranav Dhoolia, Brok Malkotsis, Traky Deng, Hanyeol Cho, Chris Jackson — 6/12
- **Medium** (gmail handle, no name correlation): Sam Valladares, YuanSheng Wang, Ming Wen, Arthur Liao — 4/12
- **Suspicious** (name/email mismatch): Kenji Saito (Japanese name, Vietnamese email nhucuong195) — 1/12
- **Manually filtered:** ElevaSync Solutions — company name, triggered new BUSINESS_SUFFIXES filter

## Lessons
1. **Business-suffix detection added.** "ElevaSync Solutions" passed all filters — "Solutions" is a business suffix, not a surname. Added BUSINESS_SUFFIXES check to is_bad_name().
2. **5/12 repos zero-yield.** Single-author or bot-filtered repos waste clone time. High star count doesn't guarantee yield — WindsurfAPI (2,931★) had zero leads.
3. **api7/aisix was the surprise winner** at only 97★ — 3 leads from the AI gateway ecosystem. Adjacent niches outperform saturated core AI topics.
