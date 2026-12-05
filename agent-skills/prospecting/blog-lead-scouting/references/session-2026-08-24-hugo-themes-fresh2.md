# Blog Scout — Aug 24, 2026 (Hugo theme repos, fresh batch 2)

## Repos scanned (all fresh — none previously harvested)

| Repo | Depth | Raw authors |
|------|-------|-------------|
| hugo-sid/hugo-blog-awesome | 150 | 49 |
| gurusabarish/hugo-profile | 200 | 47 |
| Vimux/mainroad | 200 | 46 |
| lxndrblz/anatole | 200 | 43 |
| vjeantet/hugo-theme-docdock | 150 | 42 |
| hossainemruz/toha | 200 | 34 |
| dataCobra/hugo-vitae | 150 | 28 |
| kishaningithub/hugo-creative-portfolio-theme | 150 | 25 |
| jpescador/hugo-future-imperfect | 200 | 23 |
| mivinci/hugo-theme-minima | 150 | 19 |
| HEIGE-PCloud/DoIt | 200 | 18 |
| schnerring/hugo-theme-gruvbox | 150 | 3 (THIN — small core team) |

## Yield

- 153 raw candidates (post name/email filter) → 105 net-new → **91 inserted** (14 curated drops)
- DB IDs 263429414–263429504, `source='blog-scout'`, `tags=['blogger']`, `status='new'`
- Verified via JOIN: 91 people + 91 emails, clean, zero malformed emails

## Auth-gated / skip repos (verified this session)

- `m10c/blog` — auth-gated ("could not read Username")
- `fromtheoutfit/jekyll-theme` — auth-gated
- `schnerring/hugo-theme-gruvbox` — accessible but THIN (3 authors, small core team)

## Curated drops (14)

- **Pseudonyms / garbage names:** "Memory Clutter", "Benedikt B." (single-letter last name),
  "Ha. Huynh Sam" (garbled), "JY Hsu" (initials first name), "Vaishakh GK" (initials last name)
- **Company/institutional emails (9):** @coinbase.com (Aniket Bhatnagar), @cern.ch (Marco A. Harrendorf),
  @rvohealth.com (Jordan Castillo Chavez), @ecraft.com (Jens Winberg), @smartweb.com.ua (Oleg Lomaka),
  @julianoptics.com (Jeremiah Valenzuela), @compunique.com (John Flynn Matthew), @dryg.net (Johan Blomgren),
  @hdfilm.kz (Nurmukhamed Artykaly — phone-number local part)

## Name fixes (kept, just reordered/stripped)

- `Leclerc Gwendal` → `Gwendal Leclerc` (French surname-first, no comma)
- `Michal Lauer NTBK` → `Michal Lauer` (suffix artifact)

## Notable finds

- Aral Balkan (aral@ind.ie) — well-known privacy activist / indie dev
- Edward Vielmetti (edward.vielmetti@gmail.com) — veteran open-source/community figure
- Cyril Mottier (cyril@mottier.io), Jörg Thalheim (joerg@thalheim.io) — indie devs
- Emruz Hossain (hossainemruz@gmail.com) — author of the `toha` Hugo theme
- Guru Sabarish (gurusabarisha@gmail.com) — author of `hugo-profile` theme

## Pipeline notes

Same 3-stage pipeline (clone → filter-dedupe → insert). This batch combined all three stages
into one script `clone_filter_b0824.py` (clone+filter+dedupe → net_new_b0824.json) plus
`insert_b0824.py` (curated drops + psycopg2 RETURNING id insert). Reuse these; the per-stage
files from prior sessions (clone-extract.py / filter-dedupe.py / insert-netnew.py) are equivalent.
