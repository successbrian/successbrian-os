# R85 — AI Scout Direct Clone Harvest (Aug 31 2026)

## Outcome
15 FRESH AI-vendor SDK/agent repos (blob-filtered depth-100) → 128 raw verified commit authors
→ 89 after corporate/bot filter → 15 net-new email-dedup → 10 after name-count dedup
→ **9 inserted** (dropped 1 malformed name). 100% personal-email coverage. 93% dupe rate.

## Fresh repos harvested (mark done)
| repo | stars | note |
|------|-------|------|
| anthropics/anthropic-sdk-python | 2.0K | Simon Willison + few |
| anthropics/anthropic-sdk-typescript | 1.8K | 2 |
| openai/openai-python | 27K | ~5, @openai.com dominated |
| googleapis/python-genai | 2.6K | 11, ~all @google.com |
| mistralai/client-python | 500 | 12 |
| ollama/ollama-python | 800 | ~17 |
| ollama/ollama-js | 1.5K | ~13 |
| langchain-ai/langchain | 100K | 7 |
| FlowiseAI/Flowise | 36K | 3 |
| langflow-ai/langflow | 47K | 8 |
| crewAIInc/crewAI | 32K | 4 |
| openai/whisper | 80K | ~17 |
| lightning-ai/litgpt | 11K | ~12 |
| google-gemini/cookbook | 7K | 7 |
| anthropics/courses | 8K | 7 |

## Inserted (9, source=ai-scout, tags=['ai'], status='new')
Cheong Yip, Badar Rahman, Noah Dylan, Nazrul Ansari (langchain) · Debojit Kaushik, Mike Fortman (langflow) · Oscar Blazejewski, Niko Abeler, Ashish Rai (litgpt)

## Key finding — AI-vendor SDK repos are vendor-employee dominated
SDK repos of AI vendors are filled with the vendor's OWN employee commits
(@anthropic.com, @openai.com, @google.com, @mistral.ai, @ollama.com, @langchain.dev,
@flowiseai.com, @crewai.com). These are low outreach value (already employed at an AI co).
Add a vendor-domain filter BEFORE email dedup. This extends the old "@openai.com = stale corporate"
rule to ALL AI-vendor domains. Net-new value lives in the minority of independent/community contributors.

## New garbage patterns (add to filters)
1. `Google Team Member <genai-sdk-bot@google.com>` — bot NAME lacks 'bot' token ("Google Team Member"),
   but email LOCAL part contains 'bot'/'sdk'. → add 'sdk' to is_bad_email local check + 'team member' name token.
2. `Local State <ain-soph@live.com>` — device/generic name. → 'local state' name token.
3. `Colt Steele MacBook <colt@anthropic.com>` — device suffix in name ("MacBook"). → 'macbook' name token.
4. `Arnaud dE <arnaud4000@hotmail.fr>` — malformed mixed-case 2-char surname 'dE'.
   2-char surnames are valid when proper-cased ('Li','Wu'); 'dE' is lower-then-upper = garbage. Drop.

## Frontier for R86
- Deeper re-mine (depth-1000 blob:none) of the SDK repos above (depth-100 undercounts long-lived SDKs).
- Remaining vendor SDKs untouched: openai/openai-node, openai/openai-dotnet, anthropics/* .NET/Java,
  googleapis/* genai siblings, mistralai other language clients, Flowise/langflow/crewAI deeper.
