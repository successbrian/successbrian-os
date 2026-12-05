# AI Scout Session — Aug 10c (Cron)

## Summary
- **9 leads found. 9 with emails.**
- **Method:** Direct-to-known-repos approach (no topic search stage — saved API calls)
- **Duration:** Single cron cycle (~15 min)

## Repos Mined (New — Not in Standard Topic Rotation)

| Repo | Stars | Leads | Quality |
|------|-------|-------|---------|
| `dair-ai/Prompt-Engineering-Guide` | 77K | 4 (Elvis Saravia, Sun-woo Park, Ilya Gusev, S4MFI) | A+ |
| `f/prompts.chat` | 166K | 1 (Fatih Kadir Akın) | A+ |
| `microsoft/generative-ai-for-beginners` | 117K | 2 (Korey Stegared-Pace, John Aziz) | A |
| `brexhq/prompt-engineering` | — | 2 (Steve Krenzel, Santiago Basulto) | A- |
| `linexjlin/GPTs` | — | 1 (linexjlin — no real name, skipped) | C |
| `ai-boost/awesome-prompts` | — | 1 (Adrian Vale) | B |

## Key Findings

### 1. `f/awesome-chatgpt-prompts` has been RENAMED to `f/prompts.chat`
The old repo URL returns "Moved Permanently" (HTTP 301). Update all references.

### 2. Microsoft's `generative-ai-for-beginners` is gold for AI educators
Two high-quality leads: Korey Stegared-Pace (AI Advocate @ MSFT) and John Aziz (Software Engineer). The contributors here are AI educators, not just devs — different profile from standard prompt-engineering repos.

### 3. `brexhq/prompt-engineering` yields real professionals
Brex employees contributing to their company's prompt engineering guide had real corporate + personal emails. Steve Krenzel (sgkrenzel@brex.com) and Santiago Basulto (santiago.basulto@gmail.com).

### 4. web_extract confirmed dead in cron
Error: "SearXNG is a search-only backend and cannot extract URL content." This means the `web_extract` tool is completely unavailable in cron mode. All content extraction must go through terminal (curl, gh CLI) or browser tools.

### 5. Simple DB insert pattern works for small batches
Used `psql <<'SQL'` heredoc with `ON CONFLICT DO NOTHING` + `WITH pid AS (SELECT id FROM ...)` CTEs. Simpler than the DO-block approach for <15 leads. No need for the batch .sql file pattern for cycles this small.

### 6. Two new high-yield repos to add to rotation
- `linexjlin/GPTs` — GPTs marketplace listing, over 20K stars
- `ai-boost/awesome-prompts` — prompt collection, growing community

## Leads Inserted

| ID | Name | Email | Tags |
|----|------|-------|------|
| 235236370 | Elvis Saravia | ellfae@gmail.com | ai, prompt-engineering, research, founder |
| 235236371 | Fatih Kadir Akın | fatihkadirakin@gmail.com | ai, prompt-engineering, open-source, creator |
| 235236372 | Sun-woo Park | mel.f.dev@gmail.com | ai, prompt-engineering, content-creator |
| 235236373 | Korey Stegared-Pace | korey.pace@gmail.com | ai, microsoft, educator, advocate |
| 235236374 | John Aziz | johnaziz269@gmail.com | ai, engineer, microsoft-contributor |
| 235236375 | Santiago Basulto | santiago.basulto@gmail.com | ai, prompt-engineering, developer |
| 235236376 | Ilya Gusev | mail@igusev.ru | ai, developer, nlp |
| 235236377 | Steve Krenzel | sgkrenzel@brex.com | ai, prompt-engineering, engineer, brex |
| 235236378 | Adrian Vale | asq2020@88.com | ai, prompt-engineering, open-source |

## Failed Sources (All Confirmed Dead)
- web_search for "AI prompt engineer email portfolio" → corporate homepages only
- Reddit r/PromptEngineering → JS challenge, immediate block
- PromptBase marketplace → empty page in browser (JS-rendered)
- Twitter/X search → platform pages only, no individual profiles
- YouTube, Quora, Substack → generic platform pages
- Medium search → dictionary definition results
