# Intel Collection System — design (2026-11-29)

Status: DESIGN IN PROGRESS with Brian, 2026-11-29. Requirements below are Brians words; run-location assessments are Spencers, labeled as such. OPEN: the placement question (dedicated private machinery business on DashNex vs another free cloud) is Brians to answer — nothing here assumes it. No build is staged yet.

## The pipeline (Brian, 2026-11-29 17:02)

"I would like it to collect internally first. then maybe it can use free cloud or something to process some of that prior to feeding it to the clerk."

1. COLLECT INTERNALLY FIRST — sweep what the ecosystem already holds (captures, feeds, databases, mail, existing collectors output) before looking outward. External collection is the second pass, aimed at the gaps the internal sweep exposes.
2. PRE-PROCESS in cheap/free cloud capacity — mechanical work only (Spencers boundary, stated to Brian 2026-11-29 with a 90% Maybe-Rule assessment): dedupe against what is already known, strip boilerplate, extract text, group and batch. NO classification or meaning-making outside the clerk.
3. FEED THE CLERK — pre-digested input into the existing intake (Intel Bridge capture door); the clerks classify and deep passes stay on alpha, unchanged.

## The collector catalog (Brian, 2026-11-29 17:11)

"we do need Intel gaps as part of our Intel. we also need looking out for certain pages on their new things. we need regular price and other data checks. sweeps of YouTube. enrichment of leads. web searches..."

| # | Required function | Exists today (alpha dig, 2026-11-29) | Spencer assessment — where it runs |
|---|---|---|---|
| 1 | Intel gaps as part of our Intel — what we do NOT know, tracked as first-class intel | Resolution System (staged, unbuilt) consumes absence questions; no gap register exists yet | The internal sweep produces the what-we-hold picture; gaps are the diff, emitted to the clerk as first-class gap items. Computation sits with the intel system on alpha; the collection systems duty is to surface gaps, never to silently fill them. |
| 2 | Watch certain pages for new things | changedetection.io (alpha, localhost:5000); mindell_watch.py daily pattern | Best edge fit in the catalog: cron trigger + fetch + diff + report home. |
| 3 | Regular price and other data checks | price-refresh timer, dealsdesk sweeps (price-sync, jawa-liveness, ebay-sold, hardware-watch), component_scout | Split: sources that answer a plain fetch or API run at the edge; sources needing a real browser stay on the iron. Per-source check at build time. |
| 4 | Sweeps of YouTube | Not found by name in the 2026-11-29 alpha inventory (UNKNOWN whether an existing process covers it) | Edge fit: channels publish RSS upload feeds and the Data API is a plain API — no browser needed. |
| 5 | Enrichment of leads | People Enricher health-api (alpha service); ig-enrich and the enrichment queue (Muse side) | Split: enrichment is RULED internal (2026-11-28) and its people-data joins stay on alpha; edge collectors can gather the raw public material enrichment consumes. |
| 6 | Web searches | searxng workers + name resolver + results bridge (alpha services) | SearXNG the engine stays on alpha; collectors at the edge can call search APIs (his own SearXNG endpoint or public search APIs) — fetch-shaped. |

## Boundaries carried from the record

- Enrichment and reach-out are two different systems (2026-11-28): this system collects and enriches; it never reaches out.
- Absence raises questions, never answers (intent doctrine): a gap is filed as a question, not filled by inference.
- The clerk keeps all judgment; the edge collects, holds, and mechanically cleans.
- Collection targets are private machinery knowledge — this system never lives in the public face-layer business, and it is not part of RoadChat.
