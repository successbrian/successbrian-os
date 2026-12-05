# AI Scout — Aug 12, 2026 R26 (Cron)

## Method
Direct clone harvest of 12 fresh repos across 9 new adjacent-niche topics. Zero API calls. Repos sourced via GitHub API search for fresh topics.

## Yield: 26 raw, 23 net-new (12% attrition, 0% dupe)

DB IDs: 235961708–235961730. Total AI-scout DB: 1,135.

## Top Performers

| Repo | Stars | Topic | Leads |
|------|-------|-------|-------|
| ComposioHQ/awesome-claude-skills | 72,322★ | claude-skills | 5 |
| memvid/memvid | 16,211★ | agent-memory | 5 |
| mukul975/Anthropic-Cybersecurity-Skills | 27,635★ | security-skills | 3 |
| xberg-io/xberg | 8,959★ | document-ai | 2 |
| severian42/GraphRAG-Local-UI | 2,320★ | graphrag | 2 |
| GongRzhe/Office-PowerPoint-MCP-Server | 1,851★ | mcp-office | 2 |
| techjarves/USB-Uncensored-LLM | 1,962★ | local-llm | 1 |
| llmware-ai/llmware | 14,853★ | rag | 1 |
| off-grid-ai/OGAM | 2,909★ | offline-ai | 1 |
| mihai-dinculescu/tapo | 788★ | mcp-iot | 1 |

## Zero-Yield Repos

| Repo | Stars | Topic | Why |
|------|-------|-------|-----|
| johnbean393/Sidekick | 3,309★ | local-llm | Single-author (johnbean393), all 50 commits from same person |
| LetsFG/LetsFG | 1,712★ | mcp-travel | Single-author, all commits filtered |

## All Leads

| # | Name | Email | Repo | Stars |
|---|------|-------|------|-------|
| 1 | Andy Dunn | andrew.dunn08@gmail.com | ComposioHQ/awesome-claude-skills | 72K★ |
| 2 | Yves Gugger | guggeryves@hotmail.com | ComposioHQ/awesome-claude-skills | 72K★ |
| 3 | Chenrui HU | oliverhuchnerui@gmail.com | ComposioHQ/awesome-claude-skills | 72K★ |
| 4 | Sanjay Ramadugu | sramadugu1@gmail.com | ComposioHQ/awesome-claude-skills | 72K★ |
| 5 | Anders Bech Mellson | mellson@icloud.com | ComposioHQ/awesome-claude-skills | 72K★ |
| 6 | Homan Ansari | homan.ansari@googlemail.com | mukul975/Anthropic-Cybersecurity-Skills | 28K★ |
| 7 | Andrew Barnes | bortstheboat@gmail.com | mukul975/Anthropic-Cybersecurity-Skills | 28K★ |
| 8 | Julio César Suástegui | juliosuas@gmail.com | mukul975/Anthropic-Cybersecurity-Skills | 28K★ |
| 9 | Usman Akinyemi | usmanakinyemi202@gmail.com | memvid/memvid | 16K★ |
| 10 | Saleban Olow | olow304@gmail.com | memvid/memvid | 16K★ |
| 11 | Albert Yu | dev.yufan@gmail.com | memvid/memvid | 16K★ |
| 12 | Krishna Bairagya | krishna.kdb@outlook.com | memvid/memvid | 16K★ |
| 13 | Akash Raj | rajakash3852@gmail.com | memvid/memvid | 16K★ |
| 14 | Darren Oberst | darrenoberst@gmail.com | llmware-ai/llmware | 15K★ |
| 15 | Na'aman Hirschfeld | nhirschfeld@gmail.com | xberg-io/xberg | 9K★ |
| 16 | Parman Mohammadalizadeh | prmma23@gmail.com | xberg-io/xberg | 9K★ |
| 17 | Mohammed Ali Chherawalla | mohammed.ali.chherawalla@gmail.com | off-grid-ai/OGAM | 2.9K★ |
| 18 | Haotian Zhang | htplex@gmail.com | severian42/GraphRAG-Local-UI | 2.3K★ |
| 19 | Jeremy Moss | corpusjeremy@gmail.com | severian42/GraphRAG-Local-UI | 2.3K★ |
| 20 | Joao Carmassi | joaovitorcarmassi@gmail.com | techjarves/USB-Uncensored-LLM | 2K★ |
| 21 | Bryan Thompson | bthompson@maillocker.net | GongRzhe/Office-PowerPoint-MCP-Server | 1.9K★ |
| 22 | Sam Oldak | sam@oldaks.com | GongRzhe/Office-PowerPoint-MCP-Server | 1.9K★ |
| 23 | Mihai Dinculescu | mihai.dinculescu@outlook.com | mihai-dinculescu/tapo | 788★ |

## Manual QC Removals (3)

| Name | Email | Reason |
|------|-------|--------|
| Emory L. | emory@hellyeah.com | Single-letter last name "L." — not a real surname |
| Ahmad Othman Ammar Adi. | github_me@outlook.de | Trailing period in last name, generic email |
| Tech Jarves | usaramwasi99@gmail.com | Pseudonym, zero name-email correlation |

## New Filter Gaps Discovered

1. **Single-letter last names:** "Emory L." — `len("L.")` = 2 passes the `>= 2` length check but it's clearly not a real surname. Need to detect: after stripping trailing period from each name part, if any part is a single alpha character, skip.
2. **Trailing periods:** "Ahmad Othman Ammar Adi." — the trailing period on "Adi." isn't caught by any existing filter. Need to strip trailing dots from each name part before validation.
3. **Pseudonyms with proper case:** "Tech Jarves" — title case, two words, no filter triggers, but "Tech" as a first name + zero name-email correlation = pseudonym. Hard to catch automatically; manual QC still needed.

## New Adjacent Niches Discovered (Productive)

| Niche | Example Repo | Stars | Yield | Pattern |
|-------|-------------|-------|-------|---------|
| claude-skills | ComposioHQ/awesome-claude-skills | 72K★ | 5 leads | Curated lists attract many contributors |
| security-skills | mukul975/Anthropic-Cybersecurity-Skills | 28K★ | 3 leads | AI+security crossover |
| agent-memory | memvid/memvid | 16K★ | 5 leads | Agent memory layer repos |
| document-ai | xberg-io/xberg | 9K★ | 2 leads | Document intelligence frameworks |
| graphrag | severian42/GraphRAG-Local-UI | 2.3K★ | 2 leads | GraphRAG local implementations |
| mcp-office | GongRzhe/Office-PowerPoint-MCP-Server | 1.9K★ | 2 leads | MCP for office/productivity tools |
| mcp-iot | mihai-dinculescu/tapo | 788★ | 1 lead | MCP for IoT/smart devices |

## Lessons

1. **Curated list repos (awesome-X) are goldmines** — 72K★ awesome-claude-skills produced 5 leads. Lists attract many contributors each adding their own entry. Prioritize these in future cycles.
2. **AI+security crossover is a fresh niche** — Anthropic-Cybersecurity-Skills (28K★) had real security researchers contributing, not saturated.
3. **12% attrition from manual QC** — single-letter last names and trailing periods are new filter gaps. Both now patched in clone-harvest.py.
4. **GitHub API search for fresh topics still works** — 5/8 search queries failed (rate-limited or backend issues) but 3 succeeded, finding 28 fresh repos. The pattern: use simple queries like `"gemini-cli"`, `"ai-agent"`, `"rag"` rather than complex `topic:XYZ` syntax.
5. **0% dupe rate sustained** — 3 consecutive cycles (R23, R25, R26) at 0% dupe. Fresh adjacent-niche selection eliminates the dupe problem entirely.
