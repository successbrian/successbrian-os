# AI Scout Session — Aug 11, 2026 (Round 16)

## Pipeline
- 2 of 3 rounds completed (R3 clipped by rate limit)
- R1-HIGH (4 topics, per_page=10) + R2-EMERGING (5 topics, per_page=8)
- 58 API calls total (97% of 60/hr limit)
- Standard 3-stage pipeline: search repos → get commits → extract emails+names

## Results: 9 prospects, 6 net-new (3 pre-existing), 6/6 with emails (100%)

### Net-New Leads

| Name | Email | Repo | Stars | DB ID | Topic |
|------|-------|------|-------|-------|-------|
| Mohsen Seyedkazemi Ardebili | mohsen.seyedkazemi@gmail.com | MSKazemi/kubeintellect | 7★ | 235237187 | langchain |
| Lucas Hu | ned.jchu@gmail.com | NEDONION/lobster0 | 5★ | 235237188 | ai-agent |
| Xingwei Liu | martixingwei@gmail.com | ProblemFactory/vibespace | 4★ | 235237189 | ai-agent |
| Kevin Astuhuaman | kevin.astuhuaman@berkeley.edu | trackly-app/trackly-cli | 1★ | 235237190 | ai-agent |
| Joe Black | me@joeblack.nyc | joeblackwaslike/lessons-learned | 0★ | 235237191 | llm+tools |
| D. Michael Piscitelli | dmpiscite@gmail.com | drop342/claude-gemini | 0★ | 235237192 | chatgpt+prompts |

### Pre-Existing (skipped)
Dmytro Rashko, Enes Eserkan, Luca King (3 total — 33% dupe rate)

## Source Breakdown by Round

| Round | Topics | Leads | Net-New | Notes |
|-------|--------|-------|---------|-------|
| R1-HIGH | ai-agent, llm+tools, langchain, chatgpt+prompts | 8 | 6 | 25% dupe rate — lower than average; 4/6 from ai-agent |
| R2-EMERGING | chatgpt+plugin, cursor, mcp, agentic, ollama | 1 | 0 | Luca King was dupe; all 5 topics hit but yielded only 1 prospect |
| R3-MEDIUM | Claude, llama | — | — | Skipped — rate limit exhausted at 58 calls |

## API Call Distribution (Actual)
- R1: 4 searches + 37 commit fetches = 41 calls
- R2: 5 searches + 12 commit fetches = 17 calls
- Total: 58 calls (budget exhausted before R3)

## Key Takeaways

1. **R1-HIGH carried this harvest.** 6/6 net-new from R1 topics. ai-agent dominated with 4 leads. The R2 emerging topics (promoted to primary in R15) were unusually quiet — 0 net-new from 5 topics. Volatility is expected; R1 is the reliable backbone.

2. **Rate limit budget is tighter than estimated.** Previous estimate of ~41 calls for 3 rounds was wrong — it only counted searches, not commit fetches (the real cost driver). Two full rounds consumed 58 calls. R3 is structurally at risk every cycle.

3. **33% dupe rate is below recent average** (~50%). Lower-star repos (0-7★) still produce net-new contributors that haven't been harvested yet.

4. **ai-agent topic saturation watch:** 4 of 6 net-new from ai-agent. This topic has been the top producer for multiple cycles. Eventually it will saturate like Gemini did. Not there yet — 25% dupe rate within the topic.

## Zero-Yield Topics (this round)
- R2-EMERGING: chatgpt+plugin, cursor, mcp, agentic, ollama — all 5 zero net-new (1 dupe total). Not alarming — these topics produced 44% of net-new in R15. Volatility is inherent to less-saturated ecosystems.
- R3-MEDIUM: skipped entirely

## DB State
- 809 → 815 ai-scout leads (+6)
