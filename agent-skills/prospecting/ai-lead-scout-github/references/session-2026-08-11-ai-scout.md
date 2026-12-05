# AI Scout Session — Aug 11, 2026 (Round 15)

## Pipeline
- 3 rounds: R1-HIGH (4 topics), R2-MEDIUM (2 topics), R3-EMERGING (5 topics)
- 33 search API calls + 12 commit API calls = 45 total (within 60/hr budget)
- Standard 3-stage pipeline: search repos → get commits → extract emails+names

## Results: 19 prospects, 9 net-new (10 pre-existing), 9/9 with emails (100%)

### Net-New Leads

| Name | Email | Repo | Stars | DB ID |
|------|-------|------|-------|-------|
| Soban Shankar | ssoban2004@gmail.com | langchain-ai/langchain | 143K★ | 235013968 |
| Romulo Reis | romulosistemas@hotmail.com | headroomlabs-ai/headroom | 65K★ | 235013969 |
| Wesley Liddick | dev@sub2api.org | Wei-Shaw/sub2api | 36K★ | 235013970 |
| Burak Bayır | burakbayir1@gmail.com | nexu-io/html-anything | 8K★ | 235013971 |
| Jesse Gross | jesse@kernel.org | ollama/ollama | 178K★ | 235013972 |
| Lucas Valbuena | lucknitelol@proton.me | system-prompts (x1xhlol) | 142K★ | 235013973 |
| Frank Fiegel | ahoy@punkpeye.com | awesome-mcp-servers | 91K★ | 235013974 |
| Addy Osmani | addyosmani@gmail.com | agent-skills | 84K★ | 235013975 |
| Federico Bartoli | federicobartoli@me.com | agent-skills | 84K★ | 235013976 |

### Pre-Existing (skipped)
Nicholas Tindle, Asuka Minato, Elvis Saravia, David Dias, Rod Boev, Abhay Singh, Danny Avila, Teng Lin, Tim Baek, Ásgeir Thor Johnson (10 total — 53% dupe rate)

## Source Breakdown by Round

| Round | Topics | Leads | Net-New | Notes |
|-------|--------|-------|---------|-------|
| R1-HIGH | ai-agent, llm+tools, langchain, chatgpt+prompts | 8 | 3 | 63% dupe rate — heavily saturated |
| R2-MEDIUM | claude, gemini | 4 | 2 | Claude productive; Gemini zero net-new |
| R3-EMERGING | cursor, mcp, agentic, ollama, chatgpt+plugin | 7 | 4 | 57% net-new — best ratio of any round |

## Key Takeaways

1. **R3-EMERGING is now the primary producer.** 4 of 9 net-new (44%) came from R3 topics. The emerging ecosystems (cursor, mcp, ollama) are less saturated than standard topics. Claude+API also punched above weight with 2 net-new.

2. **Gemini topic fully saturated.** 0 net-new from 8 repos. All leads were pre-existing. Consider dropping from rotation.

3. **Dedup rate climbing.** 53% this round (was ~40-55% in previous rounds). The DB now has substantial coverage of AI/LLM contributors. Emerging topics are the growth path.

4. **High-star repos still productive.** 178K★ (ollama), 143K★ (langchain), 142K★ (system-prompts) all yielded net-new contributors. Stars remain a strong quality signal.

5. **R1-HIGH saturation.** Only 3/8 net-new from the historically most productive round. ai-agent and chatgpt+prompts are heavily mined. llm+tools and langchain still produce some fresh leads.

## Zero-Yield Topics (this round)
- `Gemini+API+topic:gemini` — 8 repos, 0 net-new

## API Calls Used
- 33 search + 12 commit = 45 total (75% of 60/hr limit)
