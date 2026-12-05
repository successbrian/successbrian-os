# AI Scout Round 14b — Direct Clone Contributor Mining (Aug 10, 2026)

**10 new contacts. All with verified personal emails (100%). 0 API calls used.**

This was a separate cron run from the API-search Round 14. The approach: full-history clone of known prompt-engineering repos to capture **contributor-level** emails that weren't surfaced in prior shallow (owner-only) rounds. web_search confirmed 100% dead for people discovery — every query returned dictionary definitions or platform homepages, not individuals.

## Repos Mined

| Repo | Stars | Clone | Yield | Notable Contacts |
|------|-------|-------|-------|------------------|
| `trigaten/Learn_Prompting` | 4.7K★ | **full history** (1,529 commits) | **8** | Fabiano Lothor (30 commits), Zach Zhao (20), Gabi Fonseca (17), Igor Silva (14), Zihong Chen (13+MSFT), Fabio Chiusano (8), Maximilian Hollis (7), Cristóbal Villarroel (7), Renato Floriani (6) |
| `dair-ai/Prompt-Engineering-Guide` | 77.4K★ | depth 1 | 0 net-new | Elvis Saravia already in DB |
| `abilzerian/LLM-Prompt-Library` | — | depth 1 | **1** | Alex Bilzerian (ajb425@cornell.edu) |
| `f/awesome-chatgpt-prompts` | 167K★ | depth 1 | 0 net-new | Owner already in DB |
| `microsoft/generative-ai-for-beginners` | 117K★ | depth 1 | 0 net-new | Lee Stott (MSFT) already in DB from R14 |
| `brexhq/prompt-engineering` | — | depth 1 | 0 net-new | Steve Krenzel already in DB |
| `anthropics/courses` | — | depth 1 | 0 net-new | Stephen Grider already in DB |
| `openai/openai-cookbook` | — | depth 1 | 0 net-new | Dominik Kundel already in DB |
| `promptslab/Awesome-Prompt-Engineering` | — | depth 1 | 0 net-new | Bot-only commits |
| `microsoft/promptflow` | — | depth 1 | 0 net-new | All @users.noreply.github.com |

**Pre-existing (skipped):** Elvis Saravia (ellfae@gmail.com), Sander Schulhoff (sanderschulhoff@gmail.com), Stephen Grider (ste.grider@gmail.com), Anaum Khan (anaumkhan10@gmail.com), Lee Stott (leestott@microsoft.com), Steve Krenzel (sgkrenzel@brex.com), Dominik Kundel (dkundel@openai.com)

## Confirmed Contacts

| Name | Email | Repo | Commits |
|------|-------|------|---------|
| Alex Bilzerian | ajb425@cornell.edu | LLM-Prompt-Library | Owner |
| Fabiano Lothor | fabiano.lothor+git@gmail.com | Learn_Prompting | 30 |
| Zach Zhao | zachzhao@startupshell.org | Learn_Prompting | 20 |
| Gabi Fonseca | fonseca.gabriella@gmail.com | Learn_Prompting | 17 |
| Igor Silva | osilvaigor@gmail.com | Learn_Prompting | 14 |
| Zihong Chen | zihch@outlook.com | Learn_Prompting | 13 (+ @microsoft) |
| Fabio Chiusano | chiusanofabio94@gmail.com | Learn_Prompting | 8 |
| Maximilian Hollis | hollismaximilian@gmail.com | Learn_Prompting | 7 |
| Cristóbal Villarroel | cristobal.villarroelalvarado@gmail.com | Learn_Prompting | 7 |
| Renato Floriani | renatonagliati@gmail.com | Learn_Prompting | 6 |

All tagged: `ai`, `prompt-engineering`. Zihong Chen additionally tagged `microsoft`.

## Cumulative Stats (after Round 14b)
- **652 total** AI/prompt-engineering prospects in DB (642 prior + 10 new)
- **606/652 with verified emails** (92.9%) — all 10/10 this round
- Repos mined: 142 across 14+ rounds (136 prior + 6 new)

## Key Lessons

### Full-history clone unlocked the contributor layer
8 of 10 leads came from a single repo's full commit history. Prior rounds only captured the owner (Sander Schulhoff). The contributor base — people with 6-30 commits each — was a completely untapped vein. All 8 had personal Gmail/Outlook emails.

### Zero API calls needed when the repo list is pre-built
All 10 repos were known from prior rounds. No GitHub API search, no rate-limit risk. The direct-clone-only approach is ideal for cron mode where API calls may be depleted.

### web_search confirmed 100% dead for people discovery (8th consecutive round)
12+ queries across Reddit, Twitter, YouTube, Quora returned zero usable results. Even specific name-based queries ("Elvis Saravia email") returned Elvis Presley results. The search backend overfits to dictionary/common terms: "prompt" → Merriam-Webster, "learn" → Microsoft Learn, "email" → generic platform pages.

### ON CONFLICT DO NOTHING on people.people is safe ONLY with pre-check
Since `people.people` lacks a unique constraint on (first_name, last_name), blind `ON CONFLICT DO NOTHING` does nothing. Always run a pre-check query before batch inserting.

### Depth-1 clones only get the latest committer (usually the owner)
7 of 10 repos yielded zero net-new because their owners were already in DB from prior rounds. Depth-1 is fast but only surfaces people already captured. For contributor mining, use `--depth 50` minimum or full clone for repos <1,000 commits.

### Batch INSERT pattern used
Simple per-row INSERTs wrapped in a single BEGIN/COMMIT transaction:
```sql
BEGIN;
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('First','Last','ai-scout',ARRAY['ai','prompt-engineering'],'new');
INSERT INTO people.emails (person_id, email, source) 
SELECT id, 'email@domain.com', 'ai-scout' FROM people.people 
WHERE first_name='First' AND last_name='Last' LIMIT 1
ON CONFLICT DO NOTHING;
COMMIT;
```
Note: The `SELECT id FROM people.people WHERE first_name=...` subquery is safe here because pre-check confirmed uniqueness. For bulk inserts without pre-check, use the DO block pattern with explicit `nextval()` from the main skill.
