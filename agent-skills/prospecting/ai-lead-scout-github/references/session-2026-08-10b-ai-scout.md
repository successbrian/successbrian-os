# AI Scout Session — Aug 10, 2026 (Round 14b — Direct Clone Contributor Mining)

**This was a SEPARATE run from Round 14. Zero API calls, full-history clones only.**

## Approach
Full-history clone of known prompt-engineering repos to capture **contributor-level** emails that weren't surfaced in prior shallow (owner-only) rounds. web_search confirmed 100% dead — 12+ queries returned dictionary definitions (Merriam-Webster for "prompt", Microsoft Learn for "learn", Elvis Presley for "Elvis Saravia email").

## Results: 10 prospects, 10/10 with emails (100% coverage)

| Name | Email | Repo | Commits | DB ID |
|------|-------|------|---------|-------|
| Alex Bilzerian | ajb425@cornell.edu | LLM-Prompt-Library | Owner | new |
| Fabiano Lothor | fabiano.lothor+git@gmail.com | Learn_Prompting | 30 | new |
| Zach Zhao | zachzhao@startupshell.org | Learn_Prompting | 20 | new |
| Gabi Fonseca | fonseca.gabriella@gmail.com | Learn_Prompting | 17 | new |
| Igor Silva | osilvaigor@gmail.com | Learn_Prompting | 14 | new |
| Zihong Chen | zihch@outlook.com | Learn_Prompting | 13 (+ @microsoft) | new |
| Fabio Chiusano | chiusanofabio94@gmail.com | Learn_Prompting | 8 | new |
| Maximilian Hollis | hollismaximilian@gmail.com | Learn_Prompting | 7 | new |
| Cristóbal Villarroel | cristobal.villarroelalvarado@gmail.com | Learn_Prompting | 7 | new |
| Renato Floriani | renatonagliati@gmail.com | Learn_Prompting | 6 | new |

## Source Breakdown
- GitHub direct clone (contributor history): 10/10 (100%) — zero API calls
- web_search/Reddit/Twitter/YouTube/Quora: 0/10 (0%) — all dead ends

## Pre-Existing (skipped — already in DB from prior rounds)
- Elvis Saravia (ellfae@gmail.com) — Prompt-Engineering-Guide
- Sander Schulhoff (sanderschulhoff@gmail.com) — Learn_Prompting owner
- Stephen Grider (ste.grider@gmail.com) — Anthropic courses
- Anaum Khan (anaumkhan10@gmail.com) — Learn_Prompting contributor
- Lee Stott (leestott@microsoft.com) — MS Gen AI for Beginners
- Steve Krenzel (sgkrenzel@brex.com) — Brex prompt-engineering
- Dominik Kundel (dkundel@openai.com) — OpenAI cookbook

## Key Lessons

1. **Full-history clone of Learn_Prompting unlocked the contributor layer:** 8 of 10 leads from a single repo's 1,529-commit history. Prior rounds only captured the owner. Contributors with 6-30 commits each were completely untapped.

2. **Zero API calls needed:** All repos were pre-known. No GitHub API, no rate limits. Direct-clone-only approach is ideal for cron mode.

3. **Depth-1 clones are useless for contributor mining:** 7 repos at depth-1 yielded zero net-new because owners were already captured. Use depth 50+ or full clone.

4. **web_search is 100% dead (8th consecutive round):** Search backend overfits to dictionary terms. Not worth even attempting.

5. **Batch INSERT pre-check is mandatory:** `ON CONFLICT DO NOTHING` on people.people does nothing without a unique constraint. Always pre-check names before batch inserting.

6. **Batch pattern used:** Simple per-row INSERTs in BEGIN/COMMIT with `SELECT id FROM people.people WHERE first_name=... LIMIT 1` for email insertion. Safe because uniqueness was verified beforehand.
