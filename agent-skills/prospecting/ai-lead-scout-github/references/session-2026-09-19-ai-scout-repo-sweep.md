# Sep 19 2026 — AI Scout Full-Contributor Repo Sweep

**Time:** ~01:45 CDT | **Trigger:** Pipeline saturation (19,580+ ai-scout records, HN→GitHub at 0%)
**DB state:** 19,580 people / 17,550 emails → 26,246 people / 24,216 emails (+6,666)

## Method

Full-contributor sweep on 5 proven AI repos using `git clone --filter=blob:none --no-checkout` (downloads commit history without file blobs — fast and complete).

## Repos & Results

| Repo | Domain | Raw Pairs | New Leads |
|------|--------|-----------|-----------|
| huggingface/transformers | NLP/LLM | 2,099 | 1,497 |
| pytorch/pytorch | Deep learning | 12,807 | 5,071 |
| openai/openai-cookbook | ChatGPT | 1,754 | 136 |
| anthropics/anthropic-cookbook | Claude | 500 | 8 |
| google-gemini/cookbook | Gemini | 368 | 22 |
| **Total** | | **17,528** | **6,734** |

After dedup (email-based against 17,550 existing): **6,663 inserted** (71 rejected as dup).

## Domain Breakdown (6,666 new emails)

- Gmail: 1,854 (28%) — solo devs/entrepreneurs, highest quality
- Other/uncategorized: 4,205 (63%)
- Corporate AI: NVIDIA 74, Microsoft 60, Google 59, OpenAI 50, Amazon 25, Anthropic 4, DeepMind 4, HuggingFace 13, Twitter 8, Apple 10
- Education: 133
- Proton: 19, Outlook: 57, Org: 56

## Quality Issues Found

**Garbage that passed filters (MANUAL REJECT REQUIRED):**
- Agent Manager <agents@agent-manager.local> — product name + .local
- Cookie Monster <dwivedy.debasis@gmail.com> — cartoon character name
- Salt E2E <salt-e2e@anthropic.com> — E2E test team account
- Rc Testing <bot@huggingface.co> — bot
- Today Is.Sky.Blue.Sky <today.is.sky.blue.sky@gmail.com> — garbage name
- Vince Fulco--Bighire.Tools <vince@bighire.io> — tool name
- Ita Zaporozhets — 15+ duplicate entries across HF repos with different EC2 IPs

**Good corporate emails (verified individual engineers):**
- Nelson Elhage <nelhage@anthropic.com>
- Ioannis Antonoglou <ioannis@deepmind.com>
- Quentin Gallouédec <quentin.gallouedec@huggingface.co>
- Rodrigo Olivares <rodrigoolivares@anthropic.com>
- Dan Horgan <daniel.horgan@deepmind.com>
- Daniel Piet <dp@openai.com>

## Pipeline Script

`/tmp/ai_repo_sweep.py` — cloned 5 repos, extracted all contributors, deduped against existing DB, inserted with verification JOIN checks. All 6,663 inserts verified via `SELECT p.id, p.first_name, p.last_name, e.email FROM people.people p JOIN people.emails e ON p.id=e.person_id WHERE p.id=%s`.

## Key Lesson

When HN→GitHub is 0% and DB >15K:
1. Topic queries → 3 leads (useless alone)
2. Full-contributor repo sweep → 6,663 leads (need quality post-processing)
3. **Best approach:** Run repo sweep, then filter aggressively for personal emails and verified individual corporate emails. Manual review of >1K leads is mandatory.

## See Also

- `references/session-2026-09-19-ai-scout-saturation.md` — saturation case study
- `references/session-2026-09-19-ai-scout-topic-search.md` — topic-based commit search results (3 leads from 8 queries)
