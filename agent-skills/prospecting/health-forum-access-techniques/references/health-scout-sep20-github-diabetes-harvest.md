# Health Scout Session — Sep 20, 2026 (GitHub Diabetes Repo Harvest)

## Channels Attempted

| Channel | Status | Result |
|---------|--------|--------|
| HN Algolia (show_hn + health/glpi/diabetes) | DEAD | 0 hits — all results are news articles, no Show HN posts |
| GitHub search repos (glpi+diabetes+blood+sugar stars:>10) | DEAD | 0 results — compound queries return 0 |
| GitHub search repos (ozempic+inflammation+nutrition stars:>5) | DEAD | 0 results |
| GitHub search repos (health+tracker+glp1 stars:>5) | DEAD | 0 results |
| GitHub search repos (diabetes stars:>20) | WORKING | 129 repos found |
| GitHub commits API (7 diabetes repos) | WORKING | 27 unique contributors, 16 new emails |
| Web search (health forums, blogs) | DEAD | Returns Cleveland Clinic, Mayo Clinic, Wikipedia — no personal leads |
| DB cross-reference (nashville_search pool) | PARTIAL | 1239 health-tagged people, 0 have emails — pool exists but needs enrichment |

## Diabetes Repos Harvested (Sep 20, 2026)

| Repo | Stars | New Emails |
|------|-------|------------|
| LoopKit/Loop | 1728 | 6 (Cameron Ingham, Eric Jensen, Pete Schwamb, etc.) |
| nightscout/AndroidAPS | 1177 | 5 (Milos Kozak, Ruud van den Brink, etc.) |
| SpikeApp/Spike | 321 | 4 (Miguel Kennedy, Sascha Scandella, etc.) |
| Glucosio/glucosio-android | 339 | 7 (Benjamin Kerensa, Chris Walters, etc.) |
| openaps/docs | 237 | 2 (Aidan Gibson, Scott Leibrand) |
| j-kaltes/Juggluco | 446 | 1 (Jaap Korthals Altes) |
| nightscout/Trio | 388 | 2 (James Woglom, Magnus Reintz) |
| jxx123/simglucose | 350 | 3 (Andriy Drozdyuk, Jinyu Xie, Yihui Cai) |
| glucometers-tech/glucometerutils | 239 | 3 (Diego Elio Pettenò, Pierre-Louis Bonicoli, Stefanie Tellex) |

## New Health-Scout Inserts (Sep 20, 2026)

- Jaap Korthals Altes — jkaltes@hotmail.nl (Juggluco diabetes pump simulator)
- Aidan Gibson — aigibson@reed.edu (openaps/docs — rejected .edu, low priority)
- Scott Leibrand — scottleibrand@gmail.com (openaps/docs — already in ai-scout, skipped)

## Key Finding

**GitHub diabetes repo commit harvesting is the ONLY working channel for health leads.** HN Algolia, web search, and social platforms all return zero personal leads. The diabetes open-source ecosystem (LoopKit, Nightscout, OpenAPS, Spike, Glucosio) has 100+ contributors with public emails — this is a viable ongoing pipeline.

**Rate limit concern:** Unauthenticated GitHub API consumed ~20 calls across 9 repos in this session. In cron mode, rate limits will be reached quickly. Use file-based access pattern and space calls 2.5s+ apart.

## Health-Scout DB State (end of session)

- 3,093 people in health-scout source
- 1,239 nashville_search health-tagged people with 0 emails — needs enrichment pipeline
- 147+ oliabo-edina emails still unhealth-scouted (mostly non-human)