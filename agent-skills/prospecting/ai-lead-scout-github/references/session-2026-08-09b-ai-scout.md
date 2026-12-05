# AI Scout Session — Aug 9, 2026 (API-Based, 4 Rounds)

## Results
- **9 net-new leads** from 18 raw (50% net-new rate)
- DB IDs: 234992986–234992994
- GitHub API calls: ~50 (safe within 60/hr)
- dev.to AI tag scan: 0 leads (confirmed ~85% saturated)

## Pipeline: 4 Rounds, 15 Topics, 78 Repos

### Round 1 (HIGH YIELD): 5 topics, 50 repos
- `ai-agent+topic:ai-agent` — 10 repos
- `llm+tools+topic:llm` — 10 repos
- `langchain+topic:langchain` — 10 repos
- `prompt-engineering+topic:prompt-engineering` — 10 repos
- `chatgpt+prompts+topic:chatgpt` — 10 repos

### Round 2 (MEDIUM): 2 topics, 11 repos
- `llama+finetune+topic:llama` — 1 repo
- `openai+assistant+topic:openai` — 10 repos

### Round 3 (MEDIUM): 2 topics, 20 repos
- `Claude+API+topic:claude` — 10 repos
- `Gemini+API+topic:gemini` — 10 repos

### Round 4 (EMERGING): 6 topics, 39 repos — 6 leads found here
- `chatgpt+plugin+topic:chatgpt` — 6 repos, 1 lead
- `cursor+AI+topic:cursor` — 8 repos, 2 leads
- `cline+AI+topic:cline` — 1 repo, 0 leads
- `mcp+server+topic:mcp` — 8 repos, 1 lead
- `agentic+ai+topic:agentic` — 8 repos, 1 lead
- `ollama+llm+topic:ollama` — 8 repos, 1 lead

## Leads Inserted

| ID | Name | Email | Repo |
|----|------|-------|------|
| 234992986 | Noah Chelednik | noahchelednik@proton.me | llm-export-analytics (8★) |
| 234992987 | Joshua Victor | joshxchris098@gmail.com | AgDA-llama3.1-model (2★) |
| 234992988 | Shaikh Mariya Abdurrazzaque | mariyashaikh1008@gmail.com | RAG-AI-Learning-Assistant (1★) |
| 234992989 | Prem Purohit | prempurohit260@gmail.com | AI-Agent (0★) |
| 234992990 | Pranay Mahendrakar | mahendrakarpranay@gmail.com | mcp-hub (0★) |
| 234992991 | Jorge Morais | jorgemopanc@icloud.com | saga (1★) |
| 234992992 | Nathan Mauro | nathan.e.mauro@gmail.com | black-box (1★) |
| 234992993 | Ashish Chaurasiya | chaurasiya1ashish@gmail.com | Agentic AI Developer (1★) |
| 234992994 | Natthapol Maneechote | natthapol3011@gmail.com | the-librarium (1★) |

## Filtered Out
- **Auto-generated Outlook**: Jackson Robinson (KG9u6BNjwY@outlook.com), Joshua King (sv52aXu3bE@outlook.com) — random 10-char local parts, no name correlation
- **Corporate**: Peter Scheffler (p.scheffler@f5.com)
- **Educational**: Kelsey Steven (kelsey.steven@adadevelopersacademy.org)
- **DB Dupes**: Molnár Barna (234988287), Reggie Alcos (234988288), Sean Guo (234988289), Joshua Gillmore (234988292), Michael Nagy (5 entries)

## dev.to Supplement
Scanned `ai`, `chatgpt`, `claude`, `llm`, `promptengineering` tags. Only Orvi Das (robatdasorvi.com) found — no email on site or profile. Confirmed ~85% saturation.

## Key Learnings
1. **Round 4 with emerging topics was highest-yield** — 6 of 9 leads from cursor, mcp, agentic, ollama, chatgpt+plugin. These ecosystems aren't saturated yet.
2. **Auto-generated Outlook detection needs name-cross-check** — `len(local) > 12` heuristic misses 10-char random strings. Must cross-check local part against name components.
3. **Dupe rate now 50%** (5 of 10 raw leads from rounds 1-3 already in DB). Standard topics increasingly saturated.
4. **`chatgpt+plugin` topic cross-pollinated** with MCP ecosystem (Pranay Mahendrakar's mcp-hub appeared under chatgpt+plugin search).
5. **Batch SQL with BEGIN/COMMIT** worked cleanly — all 18 INSERTs in single session, no currval issues.
