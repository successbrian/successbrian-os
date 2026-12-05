# AI Lead Scout — Aug 29 2026 Cron Run

## Objective
Find 5-10 high-quality AI prospects (ChatGPT/Claude/Gemini/prompt engineering)
with real verifiable emails from platform sources (Reddit/Twitter/YouTube/Quora
as requested by user, plus viable fallback sources).

## Platform Reality Check

| Platform | Attempted? | Result |
|----------|-----------|--------|
| Reddit   | Yes (via web_search + curl) | **BLOCKED** — Cloudflare 403 "network security" |
| Twitter/X| Yes (via web_search + curl) | **ZERO** — static HTML shell, no emails |
| YouTube  | Web scrape attempted | **ZERO** — About tab JS-rendered; no emails in static HTML |
| YouTube  | Data API v3 (script exists) | **NOT RUN** — API key redacted in credential view; skill claims key is in script but can't verify from agent view |
| Quora    | Not attempted | **BLOCKED** — Cloudflare JS challenge (per ai-prospecting skill) |
| **GitHub commit extraction** | **Yes (direct clone)** | **HIGHEST YIELD** — 15 prospects from 10 repos |
| **Podcast RSS** | Yes | 12 candidates found, ALL already in DB (2.5M emails → saturated) |

## GitHub Clone Harvest Results

### Repos that yielded fresh leads (15/15 unique, 0 DB dupes)

| Repo | Stars | Leads | Notes |
|------|-------|-------|-------|
| bytedance/deer-flow | 81,107 | 4 | Open-source SuperAgent harness; individual contributors |
| browser-use/browser-use | 80,000 | 2 | AI browser automation; fresh frontier (R28 noted untapped) |
| headroomlabs-ai/headroom | 68,022 | 1 | AI compression; single active individual contributor |
| pixeltable/pixeltable | 1,614 | 2 | Data platform for ML; individual contributors |
| openpipe/openpipe | 5,400 | 1 | AI fine-tuning platform |
| assemblyai/assemblyai-python-sdk | 4,200 | 1 | Speech-to-text AI SDK |
| raullenchai/Rapid-MLX | 3,567 | 1 | Apple MLX wrapper library |
| langfuse/langfuse-python | 459 | 1 | LLM observability SDK |
| vivekchand/clawmetry | 401 | 1 | AI agent tooling |
| heypandax/cc-pocket | 103 | 1 | Small AI tool; depth-359 commits |

### Repos that FAILED (auth-gated, clone errors)

| Repo | Error |
|------|-------|
| huggingface/hub | `fatal: could not read Username` — private/auth-gated |
| logit-dot-io/logit | `fatal: could not read Username` — auth-gated |
| together-ai/together-cookbook | `fatal: could not read Username` — auth-gated |
| cohere-ai/cohere-py | `fatal: could not read Username` — auth-gated |
| replicate/replicate | `fatal: could not read Username` — auth-gated |

### Repos that yielded ZERO new (fully saturated by prior rounds)

| Repo | Stars | Commits scanned | Reason |
|------|-------|-----------------|--------|
| pytorch/pytorch | 70,000 | 100 | All contributors already in DB (2.5M+ emails) |
| karpathy/llm.c | 9,000 | 52 authors | All contributors already in DB |
| bitwize-ai/Logue | 165 | 389 | All filtered/already in DB |
| avibe-bot/avibe | 495 | 116 | All filtered/already in DB |
| aqua5230/usage | 306 | 100 | All filtered/already in DB |
| agnt-gg/agnt | 525 | 110 | All filtered/already in DB |

## Clone Technique

```bash
# Fastest cron-safe clone (no file blobs, shallow depth)
git clone --quiet --filter=blob:none --depth 100 "https://github.com/OWNER/REPO.git" /tmp/clone_dir
git -C /tmp/clone_dir log --all --format='%an|%ae' | sort -u
```

**Why `--filter=blob:none`**: Fetches commit metadata (author names, emails, timestamps) without downloading file contents. 10-20x faster than full clone. Confirmed working in cron mode (no `rm -rf` needed — clone to fresh `_v3`/`_v4` dirs).

**Star-count sweet spot**: Moderate-star repos (100–5000★) with individual contributors yield fresh leads at higher rates than 10K+★ corporate repos. Small repos (103–500★) can produce 1 lead even with depth 100. Avoid repos from known big orgs (huggingface, cohere, together, replicate, logit) — they're auth-gated and corporate-dominated.

## Inserted Leads (15 total, all verified)

DB IDs 277826319–277826333. All have `source='ai-scout'`, `tags=['ai']`, `status='new'`,
with `extra_data` JSON containing repo, stars, topic, and source detail. Email-level
dedup confirmed 0 pre-existing matches.

## Parallel Source Pattern

This session validated the recommended multi-source parallel pattern:
1. **Primary**: GitHub clone harvest (write clone script → run → parse output)
2. **Secondary**: Podcast RSS scout (`podcast_email_scout.py` with AI terms)
3. **Optional**: YouTube Data API v3 (`youtube_ai_scout.py`) — key verification needed

Both primary and secondary ran as background processes; results combined in a
finalize step that does cross-source dedup (by email) and DB-level dedup.
