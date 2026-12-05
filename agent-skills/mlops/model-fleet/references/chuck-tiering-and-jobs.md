# Chuck (MiniCPM5-2B) — tiering, jobs, and model facts

## The 98% tiering rule
Chuck does ONLY small, easy jobs a fine-tuned 2B can hit 98%+ on. Below 98% → next model up.
Ladder (text classification/judgment): Chuck (2B) → Penny (qwen2.5:7b) → Morpheus (qwen2.5:14b) → Atlas (qwen2.5:72b quality gate). No 3B/4B rung.
The 98% bar is an AMBIGUITY filter: low-ambiguity + high-signal + fixed-label-output = Chuck-safe.
Verify empirically: train, measure on a held-out set, keep on Chuck only if >=98%. Never assume 98%.

## Screening vs targeting
- Targeting (find the RIGHT people) = open-ended judgment; big models already struggle, a 2B won't fix it. NOT Chuck.
- Screening (flag the few that don't fit / tag the ones that do) = mechanical, high-volume, low-ambiguity. Chuck's lane.
- Brian's framing: "line up 50 records, find the 3-4 that don't fit."

## Tags, not scores
Chuck = multi-label ASSOCIATION of campaign-topic interest tags, NOT scoring/ranking.
Input: lead record (+ enrichment state). Output: the set of interest tags. Zero tags = junk (screening folds into the same pass).
Scoring/quality stays on Morpheus/Atlas. Fine-tune per campaign (Brian's campaigns: Oliabo, Got Backup, Real Estate x4 personas — realtors/contractors/investors/lenders, health professionals, crypto, AI, life insurance, health problems, budget health <=$50/mo).

## Chuck-safe job candidates (98% target)
- Ingest: staging-row QC (person vs company vs garbage/poison), source->campaign pre-tagging.
- Enrichment: next-service routing (MSV/holehe/SearXNG/maigret), result shape-validation, outstanding-task flagging ("instagram but no summary", "summary but no followers", "bio link untraced").
- Scraper output: podcast RSS owner-email validation (real vs noreply), GitHub commit email validation (real dev vs bot), Socrata row classification.
- Engagement: inbound triage (needs-reply + topic), language detection (EN/ES/Tagalog -> Gina's team).
- Tool/research-adjacent: tool selection/routing, structured arg extraction, query canonicalization, result relevance triage, tool-output validation, scraped-field extraction.

## Borderline -> Penny/bigger (NOT Chuck)
Occupation classification from sparse bio, near-duplicate person matching, lead quality scoring, intent/urgency ("ready to buy" vs browsing), enrichment cross-validation ("did Vera pull the right person").

## Discrepancy-detection funnel (knowledge-base QA, e.g. AnythingLLM)
1. Big model (DeepSeek V4 Pro) = broad scan, flag candidate discrepancies (needs reading + judgment).
2. Chuck = pairwise confirm "do these two claims conflict?" at 98%, cheap at scale ("14B vs 13B", "25% vs 30%").
3. Deterministic search = exact locations (grep/embeddings for the literal conflicting value -> doc ID + line). Never let a model point at a location — it hallucinates; search is exact.
A "quick scan" of a large corpus is never one pass — retrieval-narrow-then-read over slices. Duplication itself is findable deterministically (SQL GROUP BY filename HAVING count>1); only the CONFLICT layer needs a model.

## MiniCPM5-2B facts
- Ollama: openbmb/minicpm5-2b:q8_0 (~2.7GB). Tags: q8_0, q6_K, q5_K, q4_K, q4_0, f16.
- Native 128K context (max_position_embeddings 131072, rope_theta 5M, no rope_scaling). 32K = trivial headroom.
- GQA, only 2 KV heads -> ~42KB/token KV cache. 16K ≈ 0.7GB, 128K ≈ 5.5GB.
- Apache-2.0 (commercial + fine-tune + redistribute OK). Trainable: Base/Midtrain/SFT checkpoints + open UltraData. LoRA 1x24GB, QLoRA 8-16GB.
- CPU speed: ~15-40 tok/s gen; batched junk-flagging ≈ 5k-15k records/hr. ~1.5-2x faster than Penny (2.7GB vs 4.7GB, memory-bound).

## Quantization precision (durable)
- bf16 is LOWER precision than fp16: 7-bit vs 10-bit mantissa. bf16 is not the quality ceiling.
- Q8_0 ≈ fp16 in practice, near-lossless (~0-2% on hard tasks, ~0% on chat/classification). Real cliff starts at Q4_K and below (5-10%+).
- Q8 vs fp16 on CPU ≈ 1.5-2x faster (halved memory bandwidth), weights 4GB->2GB.
