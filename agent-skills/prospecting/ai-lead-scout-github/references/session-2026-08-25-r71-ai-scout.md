# R71 AI-Scout Session (Aug 25, 2026)

Full-contributor sweep (`git clone --filter=blob:none --no-checkout`) of 5 FRESH untouched repos.

## Result
- 227 raw-filtered → 87 net-new (129 existing in DB via email dedup, ~57% dupe)
- 100% email coverage
- DB: 13,019 → 13,106

## Repos harvested (mark done)
| Repo | Stars | Status | Note |
|------|-------|--------|------|
| microsoft/generative-ai-for-beginners | 65000 | FRESH | rich contributor pool — AI educators/enthusiasts, ~51 raw |
| microsoft/AI-For-Beginners | 40000 | FRESH | ~22 raw |
| anthropics/claude-cookbook | 8000 | FRESH | SEPARATE from anthropic-cookbook (R50) — ~60 raw incl. many @anthropic.com |
| google/generative-ai-docs | 4000 | FRESH | ~27 raw incl. @google.com devrel |
| huggingface/smolagents | 18000 | re-mine (R68 did 67) | ALL DUP — fully saturated, don't re-mine again |

## New garbage patterns caught
- Meme/joke names: "Landlocked Surfer" (yahoo), "Meigetu Nya" <gzgtwz74@gmail.com> (gibberish+random)
- Odd names: "Hi Wei" <wei1157@hotmail.com>
- Random .top domain: "Koy Zhuang" <koy@ko8e24.top>
- Joke domain: "Jack Harrington" <github@skipmail.sentienthouseplant.com>
- **Vanity `github@`/`git@` prefix** (extends R66's github@ catch): Carson Kahn <github@carsonkahn.com>, Gary Wang <git@blumia.net>
- "Priyansh Shah" <Priyanshpokemon@gmail.com> (pokemon in local — unprofessional)

## Key learnings
- **microsoft "*-For-Beginners" family is an untapped contributor-driven pool.** Both beginner repos yielded fresh gmail+corporate leads. The sibling repos (ML-For-Beginners, Data-Science-For-Beginners, IoT-For-Beginners, Web-Dev-For-Beginners) are likely the same — prioritize for R72.
- **anthropics/claude-cookbook is DISTINCT from anthropic-cookbook** (R50) — the cookbook names differ (`claude-cookbook` vs `anthropic-cookbook`). Always verify repo name via `git ls-remote`; don't assume "already did anthropics cookbook".
- **google/generative-ai-docs** (docs repo) carried real @google.com engineers + devrel, distinct from google-gemini/cookbook (R50).
- smolagents re-mine = 0 net-new (fully saturated). Don't re-mine; only fresh repos produce.

## Still-untouched for R72
- microsoft/ML-For-Beginners, microsoft/Data-Science-For-Beginners, microsoft/IoT-For-Beginners, microsoft/Web-Dev-For-Beginners (the For-Beginners family)
- google/gemini-cli + microsoft/autogen-studio (auth-gated → API commit fetch)
- mcp-iot (never found reachable repos)
- microsoft/semantic-kernel JS sibling (semantic-kernel .NET done R68, java done R69 — check if a separate JS repo exists)
- deeplearning.ai / kaggle / huggingface course repos (education niche)
