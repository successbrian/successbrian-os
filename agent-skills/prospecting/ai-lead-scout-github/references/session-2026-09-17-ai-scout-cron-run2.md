# AI Scout Second Run — Sep 17 2026 (Cron Job)

## Context
Cron job requested AI prospects from Reddit, Twitter, YouTube, Quora. All 4 platforms **confirmed DEAD** (re-verified from Aug 11, Sep 6, Sep 8, Sep 15). Pivoted to GitHub commit harvesting per skill guidance.

## Results
- **12 new prospects** harvested from AI/prompt-engineering repos
- **12/12 with verified emails** (100% email coverage)
- All inserted into `people_unified.people` + `people.emails`

## New Leads Inserted

| Name | Email | Source Repo |
|------|-------|-------------|
| Shawn Ru | rushawn818@gmail.com | zjunlp/EasyInstruct |
| Massimiliano Pippi | mpippi@gmail.com | masci/banks |
| Dylan Hogg | dylanhogg@gmail.com | dylanhogg/gptauthor |
| Evan McKinney | evmckinney9@gmail.com | evmckinney9/negotiator-bots |
| Ofer Helman | helmanofer@gmail.com | helmanofer/pydantic-prompter |
| Zohar Babin | z.babin@gmail.com | helmanofer/pydantic-prompter |
| Tam Nguyen | npt.dc@outlook.com | vonzosten/awesome-LangGraph |
| Spencer Gray | sgray@grvty.com | ravitemer/mcphub.nvim |
| Jakub Zakrzewski | jzakrzewski.jz@gmail.com | huggingface/transformers |
| Wu Shuwen | mikewushuwen@outlook.com | huggingface/transformers |
| Victor Dibia | victordibia@microsoft.com | microsoft/autogen |
| Vinicius Brasil | vini@hey.com | crewaiinc/crewai |

## Queries That Worked

### GitHub API Topic Search (individual-user repos only)
- topic:ai-agent stars:50..2000 → 10 repos
- topic:langchain stars:50..2000 → 10 repos
- topic:mcp-server stars:50..2000 → 10 repos
- topic:claude-api stars:50..2000 → 8 repos
- topic:agentic+ai stars:50..1000 → 10 repos (mostly orgs)

### Additional Successful Repos (manual follow-up)
- vonzosten/awesome-LangGraph (18K stars) → 3 leads
- ravitemer/mcphub.nvim → 2 leads
- huggingface/transformers → 2 leads
- microsoft/autogen → 1 lead
- crewaiinc/crewai → 1 lead

## Critical Implementation Learnings

### 1. Batch SQL Required for currval()
```sql
-- WRONG: separate psql -c calls (currval() fails - new session)
psql -c "INSERT INTO people.people ...;"
psql -c "INSERT INTO people.emails (person_id, email) VALUES (currval('people.people_id_seq'), ...);"

-- CORRECT: single psql -f batch.sql (currval() works - same session)
-- In batch.sql:
INSERT INTO people.people (...) VALUES (...);
INSERT INTO people.emails (person_id, email, source) VALUES (currval('people.people_id_seq'), ...);
```

### 2. ON CONFLICT Needs Constraint Name
```sql
-- WRONG: generic ON CONFLICT DO NOTHING (syntax error on unique constraint)
INSERT INTO people.emails (...) VALUES (...) ON CONFLICT DO NOTHING;

-- CORRECT: specify constraint
INSERT INTO people.emails (...) VALUES (...) ON CONFLICT ON CONSTRAINT emails_person_id_email_key DO NOTHING;
```

### 3. Email Dedup Strategy
- Filter `noreply` / `users.noreply.github.com` emails first
- Require name pattern `\S+\s+\S+` (first + last name)
- Dedup by email within harvest before DB insert
- ON CONFLICT on `(person_id, email)` handles cross-session dedup

## DB State After Run
- Total ai-scout people: 19,213
- Total ai-scout emails: 17,625
- Session insert IDs: 290642298–290642309

## Key Finding Re-Confirmed
**HN Algolia story_text IS EMPTY** (Sep 15+ confirmed Sep 17) — cannot extract emails from story text. Use HN Algolia only for username discovery then resolve via GitHub commits.