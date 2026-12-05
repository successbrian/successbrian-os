# AI Scout Session — Aug 8k, 2026

## Summary
- **7 net-new leads** from 3-round GitHub pipeline
- **0 leads** from dev.to AI tags (5 tags scanned, ~85% saturated)
- **6 dupes** filtered (in-DB by email): Danny Avila, Dheeren Tejani, Faruk Tahsin ARIK, Jesse Zhang, Mohamed Abu Rifaz, GuoQing Zhang
- **1 dupe** filtered (name match): Luke Chang (8 MSV entries)
- **6 bad emails** filtered: Eduard Lugovtsov (.lan), Adrian Vale (88.com), Hengwei Zhang (qq.com), Peng Ding (foxmail.com), Luis Pater (webmaster@)

## Net-New Leads (DB IDs 234993900–234993906)

| ID | Name | Email | Repo | Stars | Topic |
|----|------|-------|------|-------|-------|
| 234993900 | Giovanni Gravili | giovannigravili653@gmail.com | ghovax/langmesh | 0★ | ai-agent |
| 234993901 | Gordon Mickel | gordon.mickel@gmail.com | gmickel/flow-next | 674★ | ai-agent |
| 234993902 | Zohar Babin | zohar.babin@kaltura.com | zoharbabin/web-researcher-mcp | 47★ | ai-agent |
| 234993903 | Etan Joseph Heyman | etan@heyman.net | EtanHey/brainlayer | 8★ | llm+tools |
| 234993904 | Fel Kost | felkost@ukr.net | felkost/MA_systems_hl8 | 0★ | langchain |
| 234993905 | Ronen Mars | ronenmars@gmail.com | RonenMars/threadbase-streamer | 0★ | Claude+API |
| 234993906 | Simon Holliday | simon.holliday@protonmail.com | simonholliday/subroutine | 2★ | Claude+API |

## Round Details

### Round 1 (5 topics, per_page=10)
- ai-agent: 10 repos, 12 raw leads → 3 net-new (Gravili, Mickel, Babin)
- llm+tools: 10 repos, 7 raw leads → 1 net-new (Heyman)
- langchain: 10 repos, 4 raw leads → 1 net-new (Kost)
- prompt-engineering: **10 repos, 0 leads** — DEGRADED TO LOW YIELD
- chatgpt+prompts: 10 repos, 9 raw leads → 0 net-new (Adrian Vale 88.com, Jesse Zhang dupe, GuoQing Zhang dupe)

### Round 2 (2 topics, per_page=8)
- llama+finetune: 8 repos, 10 raw leads → 0 net-new (Dheeren Tejani dupe, Mohamed dupe, Hengwei qq.com, GuoQing dupe)
- openai+assistant: **8 repos, 0 leads** — DEGRADED TO LOW YIELD

### Round 3 (2 topics, per_page=8)
- Claude+API: 8 repos, 8 raw leads → 2 net-new (Mars, Holliday)
- Gemini+API: 8 repos, 7 raw leads → 0 net-new (Peng foxmail.com, Luis webmaster@)

## New Bad Email Domains Discovered
- `@88.com` (Adrian Vale: asq2020@88.com) — Chinese free email, zero name correlation
- `@foxmail.com` (Peng Ding: pding.dp@foxmail.com) — Chinese free email
- `@Mac.lan` (Eduard Lugovtsov) — no TLD, unreachable internal address
- `webmaster@` prefix (Luis Pater: webmaster@idotorg.org) — generic role-based

## API Usage
- ~54/60 requests used
- 66 repos mined across 9 topics
- 0 rate limit hits
