# AI Scout R78 — Aug 27, 2026 (huggingface-siblings saturation + fresh LLM-framework frontier)

## TL;DR
- huggingface sibling repos (tokenizers, huggingface_hub, safetensors, transformers.js, text-generation-inference, optimum) are SATURATED — NOT the fresh pool the R76/R77 note assumed.
- New frontier: LLM-framework / RAG / serving repos (llama_index, sglang, DeepSpeed, FastChat, haystack, outlines, BentoML, guidance).
- 81 raw → 69 personal → 25 net-new → inserted 10 (100% personal gmail).

## Finding 1: huggingface siblings are saturated (shared core pool)
Harvested 6 repos at depth 50 → 24 leads, 17 personal emails, 16 already in `people.emails`. Only net-new was Zhiqi Zhang <zhiqizhangg@gmail.com>.

Root cause: the huggingface org has ONE shared core contributor pool. Mining any HF repo re-surfaces the same ~50 people already captured via transformers/diffusers/datasets (R76). Do NOT re-mine HF sibling repos — the R76 "still-untouched" note was wrong.

## Finding 2: Fresh LLM-framework repos (depth-100 clone)
| repo | stars | authors (depth 100) | notes |
|---|---|---|---|
| run-llama/llama_index | 40K | 18 | RAG framework; shallow — deeper re-mine likely 100+ more |
| sgl-project/sglang | 40K | 14 | LLM serving |
| lm-sys/FastChat | 40K | 12 | Vicuna / Chatbot Arena |
| microsoft/DeepSpeed | 36K | 8 | LLM training/inference |
| deepset-ai/haystack | 20K | 7 | RAG framework |
| outlines-dev/outlines | 11K | 10 | structured generation |
| bentoml/BentoML | 12K | 7 | AI model serving |
| guidance-ai/guidance | 19K | 7 | structured generation |

All 8 confirmed FRESH (not in the R16-R76 done list). Depth 100 is shallow for 20K-40K★ repos — llama_index only surfaced 18 authors. Deeper re-mine (depth 1000+) is the R79 opportunity.

## Finding 3: Name-dedupe before insert (same-person, different-email)
Before inserting, check `(lower(first_name), lower(last_name))` against people.people. Net-new EMAIL is not sufficient — common/famous names already exist under different emails:
- "Steven Butler" <srbutler@gmail.com> — srbutler net-new, but MANY "steven butler" rows already in DB (different emails).
- "Nicholas Chammas" <nicholas.chammas@gmail.com> — many existing rows (likely his work email).

These are the SAME person, not new prospects. Dropping them avoids duplicate person records (pre-empts the R69/R70 consolidation problem at insert time).

Query:
```sql
SELECT lower(first_name)||' '||lower(last_name) FROM people.people
WHERE (lower(first_name), lower(last_name)) IN (('markus','ecker'),('siyuan','zhuang'),...);
```
If a name returns many rows, drop the lead (common name = wrong-person risk or duplicate).

## Inserted (10)
| name | email | repo |
|---|---|---|
| Markus Ecker | markus.ecker@gmail.com | run-llama/llama_index |
| Siyuan Zhuang | suquark@gmail.com | lm-sys/FastChat |
| Naveenraj Kamalakannan | therealnaveenkamal@gmail.com | microsoft/DeepSpeed |
| Shangming Cai | csmthu@gmail.com | sgl-project/sglang |
| Jikui Xie | jikuixie@gmail.com | sgl-project/sglang |
| Zhipeng Wang | zhipeng.rainbowserie@gmail.com | microsoft/DeepSpeed |
| Prathamesh Jadhav | pratameshjadhav@gmail.com | outlines-dev/outlines |
| Zupeng Wang | zupenwang@gmail.com | microsoft/DeepSpeed |
| Syed Shahmeer Ali | syedshahmeerali196@gmail.com | deepset-ai/haystack |
| Reslan Tinawi | reslan3121@gmail.com | outlines-dev/outlines |

## Schema note (verified this run)
- `people.people` has `primary_email` (text) and `extra_data` (jsonb) — use `json_build_object('repo',...,'stars',...,'topic',...)` (NOT a string scalar; `->>'repo'` must resolve).
- `people.emails` unique index: `emails_person_id_email_key ON (person_id, email)`. `ON CONFLICT DO NOTHING` works without a target column.
- DB count moved 13,233 → 13,243.

## Still-untouched for R79
- microsoft/semantic-kernel-js (API commit fetch — clone auth-gated)
- deeplearning.ai/kaggle course repos
- google/gemini-cli (auth-gated)
- deeper re-mine of the 8 R78 repos at depth 1000+ (llama_index, BentoML, guidance had small shallow pools)
