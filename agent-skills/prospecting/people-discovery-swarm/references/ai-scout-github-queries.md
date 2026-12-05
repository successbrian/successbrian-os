# AI Scout — GitHub Query Patterns & Results

## Overview
AI/prompt-engineering lead prospecting. DuckDuckGo is BROKEN for "prompt" queries (maps to medical). GitHub-only approach — verified commit emails.

## Working GitHub Repo Search Queries

**Primary strategy (Aug 10+):** Broaden beyond prompt-engineering into the LLM/AI ecosystem. Mid-range star filters (20-500★) yield higher-quality personal emails than ultra-popular repos (which tend toward corporate/noreply emails).

```bash
# Tier 1 — LLM ecosystem (highest yield)
curl -s "https://api.github.com/search/repositories?q=topic:llm+topic:ai+stars:30..500&sort=updated&per_page=8"
curl -s "https://api.github.com/search/repositories?q=topic:llamaindex+stars:>20&sort=updated&per_page=8"
curl -s "https://api.github.com/search/repositories?q=topic:rag+stars:30..350&sort=updated&per_page=8"

# Tier 2 — Platform-specific
curl -s "https://api.github.com/search/repositories?q=topic:openai+topic:chatgpt+stars:30..400&sort=updated&per_page=8"
curl -s "https://api.github.com/search/repositories?q=topic:gemini+topic:google-ai+stars:>15&sort=updated&per_page=8"
curl -s "https://api.github.com/search/repositories?q=topic:anthropic+topic:claude+stars:>10&sort=stars&per_page=8"

# Tier 3 — AI agents & tools
curl -s "https://api.github.com/search/repositories?q=topic:ai-agent+topic:llm+stars:30..400&sort=updated&per_page=8"
curl -s "https://api.github.com/search/repositories?q=topic:langchain+stars:30..300&sort=updated&per_page=8"

# Legacy (Aug 7) — pure prompt engineering, mostly saturated now
curl -s "https://api.github.com/search/repositories?q=prompt-engineering+topic:llm+stars:>20&sort=stars&per_page=10"
curl -s "https://api.github.com/search/repositories?q=topic:chatgpt+topic:ai+stars:>30&sort=updated&per_page=10"
```

**🚫 web_search is USELESS for AI lead discovery (confirmed Aug 10):** ALL queries return the same 5 generic results: OpenAI.com, Google AI, Gemini, ChatGPT, Wikipedia. DuckDuckGo maps "prompt" queries to medical (Prompt EMR/Prompt Therapy). Do not waste cycles on web_search — GitHub-only for this niche.

## 3-Stage Harvesting Pipeline

```
1. SEARCH REPOS → 2. GET COMMITS → 3. EXTRACT EMAILS + NAMES → 4. ENRICH PROFILES
```

### Stage 4 — Enrich Names from GitHub Profiles
When commit author name is a username (no space), hit `/users/{login}` to get `name` field.

### Quality Filter
- Skip `noreply.github.com` and `users.noreply` addresses
- Skip accounts where profile API returns N/A (suspended accounts)
- Require first+last name (has space) OR enrichable via profile

## Results — Aug 7, 2026 (10 leads, 100% email coverage)

| Name | Email | Signal |
|------|-------|--------|
| Cobus Greyling | greyling.cobus@gmail.com | Loop Engineering 9,940★ |
| Maxim Salnikov | salnikov@gmail.com | Microsoft, Prompt Eng Conference |
| Alex Mrynskyi | amrynsky@gmail.com | Atlassian, Agentic AI tutorials |
| Lingrui Mei | crmeirtz@gmail.com | Awesome Context Eng 3,268★ |
| Eyad Kamil | e.kam12@yahoo.com | Learn Prompting 4,725★ |
| Alexander Forbes-Reed | git@alex.forbes.red | LLM ops langwatch |
| Mihai Raulea | mihairaulea@gmail.com | AI prompt organization |
| Roy Xie | roy_xie2@apple.com | Apple, Context Engineering |
| Andrés Imlauer | suurrend3r@gmail.com | Prompt engineer, 705 followers |
| Laurie Luo | laurieluo2003@gmail.com | Privacy AI agent |

## High-Yield Repos (Aug 2026)
- `langfuse/langfuse` — 32,663★, LLM observability
- `cobusgreyling/loop-engineering` — 9,940★, AI agent patterns
- `NirDiamant/Prompt_Engineering` — 7,786★, prompt techniques (no public emails found)
- `trigaten/Learn_Prompting` — 4,725★, prompt engineering guide
- `Meirtz/Awesome-Context-Engineering` — 3,268★, context engineering survey

## Results — Aug 7 Batch 2, 2026 (18 leads, 100% email coverage)

New queries to avoid overlap with the first batch:

```bash
# LLM + prompt repos
curl -s "https://api.github.com/search/repositories?q=topic:llm+topic:prompt+stars:>40&sort=updated&per_page=8"

# ChatGPT API repos
curl -s "https://api.github.com/search/repositories?q=topic:chatgpt+topic:api+stars:>30&sort=stars&per_page=8"

# Claude AI repos
curl -s "https://api.github.com/search/repositories?q=claude+ai+topic:llm+stars:>30&sort=updated&per_page=8"

# Gemini API repos
curl -s "https://api.github.com/search/repositories?q=gemini+api+topic:ai+stars:>30&sort=stars&per_page=8"

# AI prompt + OpenAI
curl -s "https://api.github.com/search/repositories?q=ai-prompt+topic:openai+stars:>30&sort=updated&per_page=8"

# LLM prompt optimization
curl -s "https://api.github.com/search/repositories?q=llm-prompt+optimization+stars:>30&sort=stars&per_page=8"

# AI agent + system prompt
curl -s "https://api.github.com/search/repositories?q=ai-agent+system-prompt+stars:>50&sort=stars&per_page=8"

# GPT + prompt-engineering
curl -s "https://api.github.com/search/repositories?q=topic:gpt+topic:prompt-engineering+stars:>20&sort=updated&per_page=8"
```

| Name | Email | Signal |
|------|-------|--------|
| Asgeir Thor Johnson | asgeirtj@gmail.com | system_prompts_leaks (62,502★) |
| Issac Ron | issac.ron@gmail.com | f/prompts.chat (166,848★) |
| Danny Avila | danny@librechat.ai | LibreChat (41,762★) |
| Augusto Mota Pinheiro | augusto.pinheiro@botpress.com | botpress/botpress (14,852★) |
| Anoop Dawar | anoopdawar@gmail.com | ShishirPatil/gorilla (12,988★) |
| Andrew Garde Joia | drewdrewthis@gmail.com | langwatch/langwatch (3,478★) |
| Yevhenii Budnyk | y.budnyk789@gmail.com | langwatch/langwatch (3,478★) |
| Giancarlo Erra | giancarlo@widescreen.studio | SocratiCode (3,209★) |
| Jesai Tarun | jesaitarun@gmail.com | WritingTools (2,397★) |
| Justin Lee | justinlee38@outlook.com | Meta prompt-ops (852★) |
| Pedro Dias | petermdias@gmail.com | restai (513★) |
| Jiaxin Zhang | jxzhangjhu@gmail.com | Awesome-LLM-Prompt-Optimization (412★) |
| Arun Shankar | arunprshankar@gmail.com | react-from-scratch (169★) |
| Dmitriy Vasilyev | vasilyevdm@gmail.com | ai-agent-handbook (121★) |
| Robbie Calvin | robert.calvin.dev@gmail.com | codexmaster (84★) |
| Eran Raichstein | eranra@il.ibm.com | IBM — cap-evolve (37★) |
| Yash Bhaskar | yash9439@gmail.com | codetoprompt (49★) |
| Ihab Khaled | ihab.khaled94@gmail.com | ClawAI (21★) |

**Bot account filtered:** `agent@replit.com` (Replit Agent) — system account, not a real person. Pattern: names like "Replit Agent", "GitHub Actions", "Dependabot" are automated accounts — skip even if they have valid-looking emails.

## High-Yield Repos (Aug 2026, updated)
- `f/prompts.chat` — 166,848★, largest community prompt library — 2 leads
- `asgeirtj/system_prompts_leaks` — 62,502★, extracted prompts from Claude, GPT, OpenAI
- `run-llama/llama_index` — 51,528★, LlamaIndex framework — 2 leads (NEW Aug 10)
- `danny-avila/LibreChat` — 41,762★, open-source ChatGPT clone
- `langfuse/langfuse` — 32,663★, LLM observability
- `botpress/botpress` — 14,852★, open-source GPT/LLM agent hub
- `ShishirPatil/gorilla` — 12,988★, LLM function-calling training
- `Arize-ai/phoenix` — 10,968★, LLM observability — 1 lead (NEW Aug 10)
- `thedotmack/claude-mem` — 90,280★, Claude memory tooling — 1 lead (NEW Aug 10)
- `langwatch/langwatch` — 3,478★, LLM evals and agent testing — 2 leads
- `dontriskit/awesome-ai-system-prompts` — 6,131★, curated system prompts
- `avibe-bot/avibe` — 491★, AI agent framework — 2 leads (NEW Aug 10)

## Results — Aug 10, 2026 (17 leads, 100% email coverage)

**Strategy shift:** Broadened beyond pure "prompt engineering" repos into the LLM/AI ecosystem: LangChain, LlamaIndex, Gemini, Anthropic/Claude, AI agents, RAG. Used mid-range star filters (20–500★) to find less-harvested repos with active contributors.

```bash
# LLM + AI broad (stars 50-500, updated)
curl -s "https://api.github.com/search/repositories?q=topic:llm+topic:ai+stars:50..500&sort=updated&per_page=6"

# OpenAI + ChatGPT (stars 30-400)
curl -s "https://api.github.com/search/repositories?q=topic:openai+topic:chatgpt+stars:30..400&sort=updated&per_page=6"

# LangChain (stars 30-300)
curl -s "https://api.github.com/search/repositories?q=topic:langchain+stars:30..300&sort=updated&per_page=6"

# Gemini + Google AI
curl -s "https://api.github.com/search/repositories?q=topic:gemini+topic:google-ai+stars:>15&sort=updated&per_page=6"

# Anthropic + Claude
curl -s "https://api.github.com/search/repositories?q=topic:anthropic+topic:claude+stars:>10&sort=stars&per_page=6"

# LlamaIndex
curl -s "https://api.github.com/search/repositories?q=topic:llamaindex+stars:>20&sort=updated&per_page=6"

# AI agents + LLM (stars 30-400)
curl -s "https://api.github.com/search/repositories?q=topic:ai-agent+topic:llm+stars:30..400&sort=updated&per_page=6"

# RAG (stars 30-350)
curl -s "https://api.github.com/search/repositories?q=topic:rag+stars:30..350&sort=updated&per_page=6"
```

| Name | Email | Signal |
|------|-------|--------|
| Karol Wojcik | karol@blockether.com | Blockether/spel (62★) |
| Call White | cyh@zhusun.io | avibe-bot/avibe (491★) |
| Qi Qi | i@timqi.com | avibe-bot/avibe (491★) |
| Darek Dwornikowski | dariusz.dwornikowski@gmail.com | awesome-private-ai (182★) |
| Cheney Zhang | chen.zhang@zilliz.com | Zilliz — awesome-private-ai (182★) |
| Chen Yu | scheduledx@gmail.com | chatgpt-subtitle-translator (388★) |
| Fabrizio Cafolla | developer@fabriziocafolla.com | openai-crawlers-ip-ranges (31★) |
| Gerard Sans | gerard.sans@gmail.com | gemini-3-live-angular (33★) |
| Alex Newman | thedotmack@gmail.com | claude-mem — Claude memory tool (90K★) |
| Andre Landgraf | andre.timo.landgraf@gmail.com | Neon examples — RAG/LLM (78★) |
| Mikyo King | mikyo@arize.com | Arize Phoenix — LLM observability (11K★) |
| Benjamin Schloss | bschloss@swoop.com | LlamaIndex contributor (51K★) |
| Wei Liu | lw2767@163.com | HiMe AI agent (53★) |
| Zhihao GU | 1292162626@qq.com | Tinybot AI agent (188★) |
| Dmytro Rashko | dimetron@me.com | pi-go AI agent (122★) |
| Chael Gutierrez | michaelg@bike4mind.com | Bike4Mind RAG (84★) |
| Stuart Kerr | sikerr@gmail.com | ruvnet-brain AI (57★) |

**Pre-existing in DB (skipped):** Wes Sander, Anil Matcha, Affaan Mustafa, Guy Korland — all 4 already existed from prior runs. Dedup via `people.emails` pre-check before INSERT.

**Key findings:**
- Mid-range star repos (20-500★) have higher email yield than ultra-popular repos — popular repos often have noreply@ or corporate emails
- `topic:llamaindex` and `topic:rag` are under-harvested goldmines for AI leads
- Claude/Anthropic topic repos are small but contributors are high-quality (Alex Newman: 90K★ claude-mem)
- web_search is CONFIRMED useless for AI lead discovery — ALL queries return the same 5 generic results (OpenAI, Google AI, Gemini, ChatGPT, Wikipedia). Do not waste cycles on web_search for this niche.
- DuckDuckGo "prompt" queries remain broken (medical contamination). No fix expected.

## Results — Aug 10 Batch 2, 2026 (31 leads, 100% email coverage)

**Strategy:** Fresh under-harvested topics (LangGraph, CrewAI, AutoGen, MCP, LLMOps) plus different star ranges on established topics to avoid overlap with prior batches. 60 repos → 62 raw leads → 41 after quality filters → 31 net-new (24% dupe rate).

### Fresh Queries (Tier 4-5 — under-harvested)

```bash
# Tier 4 — AI agent frameworks (highest freshness)
curl -s "https://api.github.com/search/repositories?q=topic:langgraph+stars:>20&sort=updated&per_page=6"
curl -s "https://api.github.com/search/repositories?q=topic:crewai+stars:>20&sort=updated&per_page=6"
curl -s "https://api.github.com/search/repositories?q=topic:autogen+stars:>15&sort=stars&per_page=6"

# Tier 5 — Platform-specific (fresh topic names)
curl -s "https://api.github.com/search/repositories?q=topic:claude-ai+stars:>10&sort=stars&per_page=6"
curl -s "https://api.github.com/search/repositories?q=topic:gemini-api+stars:>10&sort=updated&per_page=6"
curl -s "https://api.github.com/search/repositories?q=topic:openai-api+topic:chatgpt+stars:>30&sort=updated&per_page=6"

# Tier 6 — MCP / LLMOps (under-harvested)
curl -s "https://api.github.com/search/repositories?q=topic:mcp+topic:ai+stars:>20&sort=updated&per_page=6"
curl -s "https://api.github.com/search/repositories?q=topic:llmops+stars:>10&sort=stars&per_page=6"

# Tier 7 — AI tools ecosystem
curl -s "https://api.github.com/search/repositories?q=topic:ai-tools+topic:llm+stars:>25&sort=updated&per_page=6"
```

### Results

| Name | Email | Signal |
|------|-------|--------|
| Chad Fowler | chaddiao@google.com | google-gemini/gemini-cli (106K★) |
| George Larson | george.g.larson@gmail.com | OpenHands/OpenHands (83K★) |
| Tim O'Farrell | tofarr@gmail.com | OpenHands/OpenHands (83K★) |
| Lee Stott | leestott@microsoft.com | microsoft/ai-agents-for-beginners (71K★) |
| Olivier Ruas | olivier@pathway.com | pathwaycom/llm-app (59K★) |
| Mateo Abascal | mateo@berri.ai | BerriAI/litellm (56K★) |
| Robin Narsingh Ranabhat | robinnarsingha123@gmail.com | mlflow/mlflow (27K★) |
| Necati Özmen | necatiozmn@gmail.com | awesome-claude-code-subagents (24K★) |
| Shahid Shah | info@shahnewazkhan.ca | winfunc/opcode (22K★) |
| Mark Ruvald Pedersen | wabsie@gmail.com | winfunc/opcode (22K★) |
| Xbt Lin | xbtlin@gmail.com | ai-berkshire (15K★) |
| Weili Shi | me@shi-weili.com | microsoft/magentic-ui (10K★) |
| Enrico Ros | enrico.ros@gmail.com | big-AGI (7K★) |
| Jackson Greer | jacksongreer@microsoft.com | agentgateway/agentgateway (4K★) |
| Majid Fekri | majid.fekri@edgeaiinnovations.com | memanto (1.8K★) |
| Javier Arias | me@javis-ai.com | token-monitor (1.3K★) |
| Lili Xu | llxu1@outlook.com | microsoft/mcp-gateway (776★) |
| Dipanshu Singh | dipanshuhappy@gmail.com | caspain-sdk (608★) |
| Rajiv Ranjan | rajeevranjan3412@gmail.com | caspain-sdk (608★) |
| Georgios Konstantopoulos | me@gakonst.com | nanocodex (381★) |
| Brian Love | brian@liveloveapp.com | dawnai (384★) |
| Lindo St. Angel | lindo.st.angel@gmail.com | home-generative-agent (282★) |
| Rohan Ghosh | rghosh044@gmail.com | agentswarms (153★) |
| Vasiliy Korobko | vasiliy@live.com | agentops (5.7K★) |
| Rob Heaton | robert@r.uby.dev | llm (136★) |
| Amitha Dissanayake | amitha@yaalalabs.com | agent-kernel (116★) |
| Boni Garcia | boni.garcia@uc3m.es | context-engineering (115★) |
| Tom Villani | thomas.villani@gmail.com | all2md (25★) |
| Edilson Freitas | diillson@hotmail.com | chatcli (87★) |
| Sanjeev Kumar | mishra.sanjeev@gmail.com | grantex (31★) |

**Jelly Lee** (liguodongiot/llm-action, 24K★) had 2 emails (foxmail + 163.com) — both inserted, 2 person records.

**Pre-existing in DB (skipped):** 10 leads — 24% dupe rate at this harvest depth. Ecosystem is populating; each subsequent batch surfaces fewer net-new leads. DB IDs: 235219632–235219662.

### New High-Yield Repos (Aug 10 Batch 2)

- `google-gemini/gemini-cli` — 106,440★, Google's Gemini CLI — 1 lead (Chad Fowler)
- `OpenHands/OpenHands` — 83,621★, open-source AI coding agent — 2 leads
- `microsoft/ai-agents-for-beginners` — 71,821★, Microsoft AI agent course — 1 lead
- `pathwaycom/llm-app` — 59,078★, LLM application framework — 1 lead
- `BerriAI/litellm` — 56,037★, multi-LLM proxy — 1 lead
- `VoltAgent/awesome-claude-code-subagents` — 24,182★, Claude Code agent collection — 1 lead
- `mlflow/mlflow` — 27,452★, ML platform — 3 leads
- `xbtlin/ai-berkshire` — 15,355★, AI investing analysis — 1 lead

### Cumulative Totals

| Batch | Leads | Net-New | Dupe Rate |
|-------|-------|---------|-----------|
| Aug 7 | 10 | 10 | 0% |
| Aug 7 Batch 2 | 18 | 18 | 0% |
| Aug 10 | 17 | 17 | 0% |
| Aug 10 Batch 2 | 31 | 31 | 24% |
| **Total** | **76** | **76** | — |

### Name Parsing Pitfalls

- **Academic titles:** Author names like "Tom Villani, Ph.D." break first/last name splitting. Strip `, Ph.D.`, `, PhD`, `, M.D.`, `, MD` from the name string before splitting on first space.
- **Bot account "GitHub Action":** `action@github.com` with name "GitHub Action" — this is GitHub's CI bot. Skip `action@github.com` explicitly.
- **Invalid email domains:** `bender@jarvis` (no TLD) — validate that domain contains a `.` after `@`.
- **Multi-word last names:** Names like "Robin Narsingh Ranabhat" or "Mark Ruvald Pedersen" split correctly (everything after the first space = last_name). This is fine — `people.people` has no constraint on last_name format. Do not attempt to "fix" these by guessing the boundary between middle and last name.

## Suspend-Prone Username Patterns
GitHub auto-generates usernames like `AdjectiveNounNumber` (e.g., `Topsailpediculati120`, `Robertmyerkesextremist950`). These accounts are often suspended — profiles return N/A. Their commit emails are real but the accounts are flagged. Skip these — they pollute the lead pool with unreachable contacts.
