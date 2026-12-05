# AI Scout Session — Aug 10, 2026 (Round 14)

## Pipeline
- Stage 0: Clone 3 not-mined bank repos (archestra-ai/archestra, ThinkInAIXYZ/deepchat, AstrBotDevs/AstrBot) — 1 yielded contacts
- Stage 0b: Re-mine Helicone/helicone at depth 500 (was depth 200 in R13) — zero net-new
- Stage 1: 3 API search calls — ai-agent+rust, llm+typescript, prompt-engineering+tool
- Stage 1b: Clone 3 fresh repos from API search (rohitg00/ai-engineering-from-scratch, ComposioHQ/composio, moltih-org/moltis) — all 3 yielded contacts
- Stage S: Quick dev.to scan — 6 AI tags, 1 net-new (Devansh Tiwari)

## Results: 8 prospects, 8/8 with emails (100% coverage)

| Name | Email | Repo | Stars | DB ID |
|------|-------|------|-------|-------|
| ChandraShekhar Yadav | csyadav0513@gmail.com | rohitg00/ai-engineering-from-scratch | 46K★ | 234990935 |
| Mobasshir Bhuiya | mobasshirbhuiyan.shagor@gmail.com | rohitg00/ai-engineering-from-scratch | 46K★ | 234990936 |
| Philippe Laval | philippe.laval.1968@laposte.net | rohitg00/ai-engineering-from-scratch | 46K★ | 234990937 |
| Anshu Garg | contactanshu09@gmail.com | ComposioHQ/composio | 30K★ | 234990938 |
| Rahul Tarak | cryogenicplanet@gmail.com | ComposioHQ/composio | 30K★ | 234990939 |
| Ruochen Pan | badbatch0x01@gmail.com | AstrBotDevs/AstrBot | 38.8K★ | 234990940 |
| Devansh Tiwari | devanshtiwari365@gmail.com | dev.to #ai | — | 234990941 |
| Fabien Penso | gpg@pen.so | moltih-org/moltis | 2.8K★ | 234990942 |

## Source Breakdown
- GitHub direct clone (API-discovered): 6/8 (75%) — 3 API calls
- GitHub direct clone (bank): 1/8 (12%) — zero API calls
- dev.to supplement: 1/8 (12%) — zero API calls, ~92% saturated now

## Zero-Yield Repos (do not re-clone)
- `ThinkInAIXYZ/deepchat` — all unparseable handles (duskzhen, xiaomo, yyhhyyyyyy, zerob13)
- `Helicone/helicone` depth 500 — zero net-new (Connor Loi, Evgeny Astapov, Justin Torre all found at R13 depth 200)
- `archestra-ai/archestra` — 1 contact (Mark Novikov) but pre-existing from R10

## Pre-Existing (skipped)
- Mark Novikov — piercypixel@gmail.com (from archestra-ai/archestra, already in DB from R10)

## Key Lessons
1. **Helicone depth 500 fully saturated:** Zero net-new. The contributor base is fully mined at current depths. Remove from re-mine queue.
2. **API search still finding fresh gems:** `rohitg00/ai-engineering-from-scratch` (46K★) completely unmined, yielded 3 contacts. `ComposioHQ/composio` (30K★) yielded 2.
3. **Bank repos thinning out:** Only 1 of 3 bank repos produced net-new. The not-mined bank needs replenishment from API search.
4. **dev.to still scraping 1/cycle:** At ~92% saturation, worth the 5-min supplement.
5. **AstrBot Chinese-dominated but still yielded Ruochen Pan:** Don't skip entirely — at least clone and check first few emails.

## New Not-Mined Bank (for Round 15)
| Repo | Stars | Source |
|------|-------|--------|
| `rohitg00/ai-engineering-from-scratch` | 46K★ | Re-mine depth 200 |
| `ComposioHQ/composio` | 30K★ | Re-mine depth 200 |
| `TabularisDB/tabularis` | 4K★ | ai-agent+rust search |

## Re-Mine Queue
| Repo | Current Depth | Target Depth | Status |
|------|---------------|--------------|--------|
| Helicone/helicone | 500 | — | DONE — fully saturated, no further re-mine needed |

## API Calls Used
- 3 search calls (ai-agent+rust, llm+typescript, prompt-engineering+tool)
- 0 commit API calls (all direct clone)
- Total: 3/60 hourly limit (5%)
