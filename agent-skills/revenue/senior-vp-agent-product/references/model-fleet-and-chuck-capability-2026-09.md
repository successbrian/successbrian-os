# Named model fleet + Chuck capability map (Sep 16, 2026)

## Fleet canon (authoritative, no-conflation)

- **Chuck** — MiniCPM5-2B (q8_0, 2B, ~2.7GB) — narrow-task specialist: lead tagging,
  classification, routing, filtering. Absorbed the old Router job (qwen2.5:1.5b removed).
- **Penny** — qwen2.5:7b — extraction workhorse (heavier classification, structured data).
- **Morpheus** — qwen2.5:14b — deep analysis / intelligence discovery.
- **Shakespeare** — llama3.3:70b — long-form content writing.
- **Prometheus** (32K/128K) — long-context reasoning.
- **Vision / Code / Embeddings / Speech** — functional specialists.

Current ACTIVE local Ollama models: Chuck + Penny only. (qwen3:8b removed — was dead weight,
zero active references. qwen2.5:1.5b Router folded into Chuck.)

## Chuck = the "mechanical worker" layer

Chuck's ceiling is "perfect mechanical worker" — every narrow, high-volume, judgment-light
classification/tagging/triage/filtering/extraction job, at 98%+ accuracy on well-defined tasks,
near-zero cost. It can NOT do: scoring/ranking, long-form writing, open-ended reasoning, fuzzy
near-duplicate matching at scale, math, long-document intelligence, vision, code.

Load-share estimate (unverified, pending token telemetry task 15264):
- By count of individual jobs: ~60-70% are mechanical / Chuck-able.
- By token/cost volume: ~5-15% (heavy agent reasoning + content dominate token burn).
So Chuck's leverage is VOLUME of jobs, not token-bill savings.

Why Chuck is the right FIRST public demo: smallest/cheapest/fastest to train; a 2B QLoRA
fine-tune fits in ~2GB and trains in minutes-to-hours (a 70B needs a multi-GPU rig + days).
Baseline today is ~zero active use (downloaded but no live caller) — so a before/after
accuracy number on a real job is dramatic, not incremental.

## Candidate narrow jobs Chuck can absorb (from capability map, currently manual or external)

1. Lead topic tagging (current role — multi-label campaign interest)
2. Staging row QC — person / company / garbage / poison
3. Enrichment result validation — pass/fail per field
4. Email validation — real vs noreply vs bot (podcast RSS, GitHub commits, scraped)
5. Lead quality scoring — hot/warm/cold, has-email, likely-buyer
6. Language detection (EN/ES/Tagalog)
7. Spam/bot filtering (inbound leads, messages, comments)
8. Intent classification (sales / support / spam / unsubscribe)
9. Reply sentiment / triage
10. Listing condition grading + category tagging (DealsDesk)
11. Content topic tagging + comment moderation (CMS)
12. Search-result relevance triage — keep/discard
13. Task routing (the Router job Chuck now owns)
14. Log/error classification + alert triage

(Subagent's original $ figures for these were INVENTED estimates — discard, never quote.)

## Efficiency math (why the stack works)

Do work with Chuck vs a larger model: SAVE money (local ~$0/token vs cloud per-token burn) +
GAIN speed (2B is dramatically faster, higher throughput on same box) + EASIER to train (cheap
enough to re-train constantly = the "agents train their own models" loop is affordable).
