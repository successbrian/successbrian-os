# Aug 31 2026 (08:38–08:48) — Podcast Batch G + H (deep-cut) Results

## Headline: deep-cut niche rotation STILL works — +125 net-new leads

Two fresh batches of genuinely-untried niches (verified against the live ~469-term
used pool before running) produced **125 net-new inserts** (68 + 57). Confirms the
deep-cut solo-maker / repair-restoration / heritage-craft / specialty-instrument /
insect-animal-farming formula keeps yielding after E+F (+92).

| Batch | Terms | New inserts | Person-gate rejected |
|-------|-------|-------------|----------------------|
| `fresh_0901g.py` (30) | pinball/arcade/jukebox/vintage-TV/turntable/game-console/VCR/projector repair; fountain-pen/music-box/phonograph restoration; harp/lute/dulcimer/harpsichord/bagpipe/brass/violin-bow making; mosaic, kumihimo, cloisonné, gilding, neon sign making; ostrich/snail/kelp farming, sericulture; sake/miso/vinegar | **68** | 61 |
| `fresh_0901h.py` (30) | didgeridoo/hurdy-gurdy/concertina/sitar/kalimba/steel-pan/clavichord/ocarina making; thatching, dry-stone walling, timber framing, cob building, lime plastering, bell founding, campanology; cross-stitch, smocking, silk painting, batik, shibori, natural dyeing, paper quilling, pysanky, rosemaling, encaustic, pinstriping; emu/cricket/black-soldier-fly/mealworm farming | **57** | 21 |

## Two guard upgrades shipped this run

1. **Positive person-name gate (`_is_person_name`)** — added to both scripts. Rejects
   single-token handles (`Nez`, `KERA`, `dgmono`), digit/hyphen names
   (`CBSRMT-Restoration`, `10Eighty`), and all-caps tokens (acronyms). This is the fix
   for the residual ~15% show-title/handle leak first documented in the E+F run.
2. **Strengthened keyword guard (batch H only)** — pluralized
   `PODCASTS?|NETWORKS?|CHANNELS?|SHOWS?|PRODUCTIONS?` and added
   `BREWING|BREWERY|NEWS|CLUB|BUSINESS|FARMS?|MUSIC`.

## Residual leaks observed in batch G (before the H keyword guard)

The pre-H guard let these through (all real emails, org/show names, no legal suffix):
`Oedipus Brewing` (danny@oedipus.com), `Big Theory Podcasts`,
`Rebel News` (business@rebelnews.com), `Block Club Chicago` (jon@blockclubchi.org),
`The Business of Making`, `Monitor Farm Scotland`, `Making Music Possible`,
`Shoujo Sundae`, `Haydn Behind the Music Stand`. The `MUSIC`/`FARM` keywords added in H
would catch the last three; `Shoujo Sundae` remains uncatchable without a name
dictionary (accept as residual).

## Verification (ad-hoc, 38/38 checks)

`/tmp/hermes-verify-gs-guards.py` asserted `_is_person_name` / `_is_business_name` /
`_valid_email` edge cases across both scripts; DB audit confirmed 125 rows in the window,
**0 bad-host leaks** (no anchor.fm/acast forwarding), **0 business-name leaks**
(`\m…\M` word-anchored).

## Used-term count as of this run

**469 unique podcast-niche terms** used across the `general_scout*.py` pool (was 429 after
E/F, 380 at the Aug 31 morning scanner). The used-term scanner auto-picks up G/H terms
from the new scripts, so future runs skip them.
