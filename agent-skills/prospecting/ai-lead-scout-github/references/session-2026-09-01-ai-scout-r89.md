# AI Scout Run 89 — Sep 1 2026 (cron, AI-specialist lead scout)

Fresh-repo direct-clone harvest (blob-filtered `--filter=blob:none --no-checkout --depth 100`),
12 repos, all previously UNMINED. 99 raw candidates → 9 net-new inserted (100% email coverage).

## Repo yield (candidates / authors)
| repo | candidates | authors | notes |
|------|-----------|---------|-------|
| openai/evals | 14 | 38 | **single highest** — LLM evals; real researcher pool (Lorenzo Pacchiardi @stats.ox.ac.uk) |
| agno-agi/agno | 12 | 46 | AI agent framework (phidata rename) |
| huggingface/lerobot | 11 | 38 | embodied/robotics AI |
| NVIDIA/TensorRT-LLM | 10 | 45 | LLM serving; ~7 @nvidia.com corp |
| deepseek-ai/DeepSeek-V3 | 9 | 30 | hot open LLM |
| QwenLM/Qwen2.5 | 9 | 34 | incl. @alibaba-inc.com corp |
| microsoft/BitNet | 9 | 31 | 1-bit LLMs; Shuming Ma (PKU, actual paper author) |
| Lightning-AI/pytorch-lightning | 9 | 25 | ML framework |
| vercel/ai | 6 | 18 | Vercel AI SDK |
| langfuse/langfuse | 6 | 14 | LLM observability |
| langgenius/dify | 2 | 30 | **low** — dominated by @dify.ai corp emails |
| gradio-app/gradio | 2 | 7 | ML demo framework |

## Insert results
- Curated 18 best personal-email candidates → 7 net-new (11 already in DB).
- Second pass (6 more distinctive personal-email leads) → 2 net-new (4 already in DB).
- **Total: 9 net-new inserted**, 13 skipped as already-present. Pool at ~16,570 → ~16,579 ai-scout people.

Inserted (id, name, email, repo):
- Gaurav Arora — whoarora@gmail.com — vercel/ai
- Brian Zhang — brian.w.zhang@gmail.com — vercel/ai
- Kevin Dawkins — kkdawkins@gmail.com — vercel/ai
- Oliver Jaffe — oliver.jaffe@hotmail.co.uk — openai/evals
- Shuming Ma — shumingma@pku.edu.cn — microsoft/BitNet
- Jason Davies — jason@jasondavies.com — microsoft/BitNet
- Goran Jelic-Cizmek — jcgoran@protonmail.com — microsoft/BitNet
- Haoming Song — haomingsong24@gmail.com — huggingface/lerobot
- Caroline Pascal — caroline8.pascal@gmail.com — huggingface/lerobot

## Notable
- **Shuming Ma @ PKU (shumingma@pku.edu.cn)** = actual BitNet (1-bit LLM) paper author, high-value AI researcher.
- These 12 repos are now harvested at depth 100 — future yield from them requires blobless full-history re-mine (the depth-100 pass undercounts, same as R79/R80 on llama_index/vllm).

## Filter gap observed (ad-hoc script, not the skill)
The one-off harvest script's `BAD_EMAIL_SUBSTR` had `.localdomain` but NOT bare `.local`, so
`eolika@MacBook-Pro-Roman.local` (mDNS) slipped into raw candidates. Manual curation dropped it.
The ai-prospecting / ai-lead-scout-github skills already document `.local` + `.lan` as bad — just
make sure any NEW ad-hoc extraction script includes bare `.local` (and `.internal`, `.localhost`,
`.invalid`) in the bad-suffix set, not only `.localdomain`.

## Next frontier (R90)
- Deep re-mine (blobless full history) of the R89 bank: openai/evals, lerobot, BitNet, TensorRT-LLM, agno, pytorch-lightning.
- Untested fresh: langchain-ai/langchainjs, mistralai/mistral-inference, pytorch/executorch, NVIDIA/NeMo siblings, gradio/streamlit deep re-mine.
