# R86 (Aug 31) — Fresh AI-framework/vector-DB repo harvest

## Result
- 12 repos targeted (blob-filtered `--depth 100`), 1 auth-gated
- 177 raw candidates passed filters
- 100 already in DB (56% dupe)
- 77 net-new after email dedup + vendor-domain filter
- **Inserted 10** (100% personal gmail), source=`ai-scout`, tags=`['ai']`, status=`new`

## Repo yield (passed after filters)
| Repo | Passed | Niche |
|------|--------|-------|
| BerriAI/litellm | 74 | LLM gateway (single biggest) |
| allenai/OLMo | 25 | open-LLM training |
| livekit/agents | 15 | voice AI agents |
| weaviate/weaviate | 15 | vector DB |
| composiohq/composio | 14 | agent tooling |
| huggingface/smolagents | 10 | agent framework |
| lancedb/lancedb | 7 | vector DB |
| phidatahq/phidata | 7 | agent framework |
| openai/openai-agents-python | 5 | agent SDK |
| griptape-ai/griptape | 3 | agent framework |
| iterative/dvc | 2 | MLOps |
| dstack-ai/dstack | CLONE FAIL (auth-gated) | ML infra |

## Auth-gated (NEW)
`dstack-ai/dstack` → `fatal: could not read Username for 'https://github.com'` — add to the known auth-gated skip list.

## Inserted prospects (10, all name_count=0, personal gmail)
| Name | Email | Repo |
|------|-------|------|
| Sushmitha Mallesh | sushdec6@gmail.com | composiohq/composio |
| Malay Vasa | malayvasa@gmail.com | composiohq/composio |
| Sam Alghaithi | alghaihtia@gmail.com | phidatahq/phidata |
| Rohit Funde | rrfunde@gmail.com | livekit/agents |
| Ameya Khare | ameyakha@gmail.com | livekit/agents |
| Daniel Cadenas | dcadenas@gmail.com | BerriAI/litellm |
| Akshita Bhagia | akshita23bhagia@gmail.com | allenai/OLMo |
| Sarah Wiegreffe | wiegreffesarah@gmail.com | allenai/OLMo |
| Jack Ye | yezhaoqin@gmail.com | lancedb/lancedb |
| Weston Pace | weston.pace@gmail.com | lancedb/lancedb |

DB IDs 282224484–282224493.

## Notes
- composiohq/composio also surfaced `@composio.dev` staff emails (Soumya Medapati, Soham Basu, Sarah Simionescu, Kshitij Jhunjhunwala, Palash Kala, Shrey Singla) and livekit/agents surfaced `@rayano.ai` + `@sarvam.ai` work emails — these are real AI-company staff but work-email, not personal; filtered from the top-10 selection by preference.
- 67 net-new candidates remain in `/tmp/ai_scout_final.json` for a larger batch if wanted.
- Harvest/dedup scripts were `/tmp/ai_harvest_script.py` + `/tmp/ai_dedup_script.py` (self-contained, write_file + terminal — no execute_code).
