---
name: daily-market-seo-research
description: "Use for daily market/SEO research via SearXNG to n8n."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [research, seo, searxng, n8n, anythingllm, postgres, cron, altair]
    related_skills: [n8n-workflow-management, second-brain, daily-deep-research, seo-blog-management]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Daily Market + SEO Research Engine

Altair's daily routine for market + SEO intel discovery, routing to PostgreSQL and
AnythingLLM via n8n. This is the LLM-driven "central brain" workflow; the mechanical
plumbing lives in `/home/successbrian/scripts/daily_research.py`.

## Architecture

| Component | Role |
|-----------|------|
| **Altair (Hermes Agent)** | Central brain. Cron-triggered; judges signal, enriches summary/keywords, spawns sub-agents. |
| **SearXNG (VPS hub)** | Lightweight discovery. `http://100.118.196.66:8888` |
| **n8n (Node Zero)** | Data router. Receives JSON webhook, splits to PG + AnythingLLM. `http://100.118.196.66:5678` |
| **PostgreSQL** | System of record. `daily_research` schema (URL vault + SEO metrics + project taxonomy). |
| **AnythingLLM** | RAG layer. Ingests summary text per project workspace. |
| **SBOS** | Queries PG for raw metrics + AnythingLLM for synthesized insights. |

## Execution Pipeline

1. **TRIGGER** — Hermes cron (daily) fires. Altair loads this skill + `second-brain`.
2. **DISCOVER** — route queries through SearXNG on the VPS hub (`daily_research.py` `--project X`).
3. **STRUCTURE** — parse results → high-signal URLs, summaries, SEO keywords → JSON payload.
4. **ROUTE** — POST JSON to n8n webhook `http://100.118.196.66:5678/webhook/daily-research`.
5. **STORE** — n8n splits: URLs + signal_score → PG; SEO keywords → PG (+ junction); summary → AnythingLLM (then `is_ingested=TRUE`).

## JSON Contract (what n8n receives)

```json
{
  "project": "CryptoStreemz",
  "generated_at": "2026-09-14T18:50:00+00:00",
  "engine": "searxng-vps",
  "sources": [
    {"url": "...", "domain": "...", "signal_score": 85, "summary": "...", "seo_keywords": ["..."]}
  ]
}
```

n8n maps `project` → `daily_research.projects.name` for `project_id`.

## Database Schema — a graph, not a tree (`daily_research` schema, ecosystem_central)

The domain is modeled as **nodes + many-to-many edges**. A URL or keyword is a standalone
node that can connect to MULTIPLE projects and other nodes — no single `project_id` parent
FK (that would force a tree and duplicate content shared across projects).

### Nodes (3)
- **projects** — (id UUID PK, name UNIQUE, status, created_at). Seeded: CryptoStreemz, Oliabo, Got Backup, General SEO.
- **url_sources** — the vault (id UUID PK, url TEXT UNIQUE, domain, signal_score 0-100, is_ingested bool, discovered_at). UNIQUE(url) = idempotent webhook.
- **seo_keywords** — (id UUID PK, keyword, search_volume, difficulty, intent, logged_at).

### Edges (5, all many-to-many)
- **project_url_mapping** (project_id, url_id) — which projects a URL is relevant to.
- **project_keyword_mapping** (project_id, keyword_id) — which projects a keyword serves.
- **source_keyword_mapping** (source_id, keyword_id) — which keywords a URL ranks for.
- **source_references** (source_id_from, source_id_to, relation_type) — URL → URL citations.
- **keyword_relations** (keyword_id_a, keyword_id_b, relation_type) — keyword → keyword (related/broader/narrower).

### n8n mapping (graph, not tree)
The n8n workflow inserts NODES first (`url_sources` / `seo_keywords` with ON CONFLICT DO
NOTHING), then creates EDGES (`project_url_mapping`, `project_keyword_mapping`,
`source_keyword_mapping`). A URL discovered for one project can be linked to a second
project later without duplication.

The schema is DBA-managed (`sudo -u postgres psql -d ecosystem_central`); `successbrian`/`altair`/`dealsdesk` have DML only.

## Project → Queries (edit `PROJECT_QUERIES` in the script, not here)

CryptoStreemz, Oliabo, Got Backup, General SEO each carry 3 discovery queries. Keep
queries niche-specific; the LLM layer is what separates signal from generic noise.

## Run (manual — refine before locking to cron)

```bash
python3 /home/successbrian/scripts/daily_research.py --selftest          # offline smoke
python3 /home/successbrian/scripts/daily_research.py --list-projects
python3 /home/successbrian/scripts/daily_research.py --project Oliabo --dry-run   # preview, no POST
python3 /home/successbrian/scripts/daily_research.py --project Oliabo            # real POST
```

## Pitfalls

- **SearXNG under-matches niche queries** — for "crypto MLM compensation plan" it returns
  generic crypto homepages (coinmarketcap, crypto.com). Do NOT trust raw script output as
  high-signal; the LLM (Altair) MUST filter/score results. This is the whole point of the
  central-brain architecture.
- **n8n webhook may not exist yet** — the receiving workflow (webhook → PG insert + AnythingLLM
  push) is phase 2. A POST to a missing webhook returns 404; that's expected until built.
- **Idempotency** — UNIQUE(url) means n8n can fire blind; duplicate URLs are rejected, no bloat.
- **is_ingested flag** — if AnythingLLM rate-limits, URL stays vaulted with is_ingested=FALSE;
  a secondary hourly n8n sweep retries failed embeddings (partial index on un-ingested rows).
- **Do NOT use the n8n REST API key in the skill references blindly** — the hardcoded key
  (`n8n_api_b56ebf...`) is stale (401). Webhook POSTs don't need it; only `/rest/*` does.
- **Schema ownership** — `daily_research` is owned by postgres. DDL requires `sudo -u postgres`.

## Phase 2 (pending — do not lock cron until done)

1. Build the n8n receiving workflow (webhook → PG inserts + AnythingLLM doc ingestion).
2. Confirm AnythingLLM workspace per project + API key.
3. Register the Hermes daily cron with this skill + `--project` fan-out.
4. Backfill a few manual runs to tune queries + LLM filtering before unattended cron.
