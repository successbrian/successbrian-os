# R87 (Aug 31) — Fresh adjacent-niche harvest (vector-DB / voice-AI / observability / doc-parser)

## Result
- 12 repos targeted (blob-filtered `--depth 100 --filter=blob:none`), 0 auth-gated this round
- 113 raw leads passed filters → 29 net-new after email-dedup + name-count dedup (74% dupe)
- **Inserted 10** (100% personal email: gmail/me.com/mac.com/personal-domain), source=`ai-scout`, tags=`['ai']`, status=`new`

## Repo yield (passed authors, after vendor-domain filter)
| Repo | Authors | Niche |
|------|---------|-------|
| pipecat-ai/pipecat | 54 | **voice AI agents — GOLDMINE** (single biggest fresh yield) |
| meta-llama/llama-stack | 12 | LLM stack |
| camel-ai/camel | 9 | agent framework |
| instructor-ai/instructor | 9 | structured outputs |
| microsoft/markitdown | 9 | AI doc parser |
| agentops-ai/agentops | 8 | agent observability |
| langfuse/langfuse | 4 | LLM observability |
| chroma-core/chroma | 3 | vector DB (mostly @trychroma.com staff) |
| llmware-ai/llmware | 2 | RAG |
| langroid/langroid | 2 | multi-agent |
| langwatch/langwatch | 2 | LLM observability |
| traceloop/openllmetry | 0 | LLM observability (zero yield) |

## Inserted prospects (10, all personal email)
| Name | Email | Repo |
|------|-------|------|
| Emanuele Meazzo | 619619.psp@gmail.com | microsoft/markitdown |
| Corvin Jaedicke | c.jaedicke@me.com | pipecat-ai/pipecat |
| Fabio Catalano | fabio.catalano372@gmail.com | microsoft/markitdown |
| Howard Gil | howardbgil@gmail.com | agentops-ai/agentops |
| Hwuiwon Kim | hwuiwon.kim@gmail.com | pipecat-ai/pipecat |
| Om Chauhan | omchauhan64408@gmail.com | pipecat-ai/pipecat |
| Waldek Maleska | w.maleska@gmail.com | pipecat-ai/pipecat |
| Guillermo Dols | guille@gdols.dev | microsoft/markitdown |
| Vinicio Naranjo | vinicio@aivora.es | pipecat-ai/pipecat |
| Ellis Low | lifto@mac.com | meta-llama/llama-stack |

DB IDs 283186139–283186148.

## Notes / new pitfalls
- **`pipecat-ai/pipecat` is a fresh voice-AI goldmine** (56 authors, 54 net-new) — was NOT in any prior round list. Voice-AI is an under-harvested adjacent niche. Re-mine at depth 1000 next run.
- **New bot-name pitfall:** `"LangWatch Agent" <rogerio+langwatchagent@langwatch.ai>` slipped all filters — the surname "Agent" is NOT in BAD_NAME_TOKENS (only 'bot' variants are). Add `'agent'` as a surname/suffix check (name ending in "Agent" = bot/org account, not a person).
- **Work emails at AI companies still dominate the raw pool** (daily.co, perplexity.ai, cartesia.ai, x.ai, krisp.ai, deepgram, redhat, zendesk, etc.). These are real AI-company staff but work-email, not personal. The curated top-10 deliberately chose personal email (gmail/me.com/mac.com/personal-domain). If needing more volume, the @daily.co / @perplexity.ai / @x.ai staff are legitimate AI practitioners (just bounce risk when they move).
- Fresh repos now harvested (mark done): chroma-core/chroma, camel-ai/camel, langroid/langroid, pipecat-ai/pipecat, llmware-ai/llmware, instructor-ai/instructor, langfuse/langfuse, traceloop/openllmetry, agentops-ai/agentops, microsoft/markitdown, meta-llama/llama-stack, langwatch/langwatch. DB now ~14,522 ai-scout emails.
