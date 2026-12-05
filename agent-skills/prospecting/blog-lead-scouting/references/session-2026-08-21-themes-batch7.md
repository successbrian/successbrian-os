# Blog Scout — Themes Batch 7 (Aug 21, 2026)

## Result
49 net-new prospects inserted (DB IDs 245676687–245676743). All real name + personal/domain email.

## Repos harvested (7, all cloned clean, no auth-gates)
| Repo | Raw authors | Notes |
|------|-------------|-------|
| luizdepra/hugo-coder | 102 | Hugo theme — richest pool this session, 200 depth |
| dillonzq/LoveIt | 70 | Hugo theme (LoveIt) — rich CN/global pool |
| probberechts/hexo-theme-cactus | 67 | Hexo theme |
| chrismwilliams/astro-theme-cactus | 18 | Astro theme |
| mrmierzejewski/hugo-theme-console | 16 | Hugo theme |
| g1eny0ung/hugo-theme-dream | 12 | Hugo theme |
| xaoxuu/hexo-theme-stellar | 6 | Hexo theme — THIN at depth 200 (squash-merged/solo) |

## Funnel
291 raw unique authors → 113 after name/email filter → 55 net-new (DB-deduped) → 49 after final curation.

## Curation drops (company/hostname/institutional)
Dan Cuomo (dcuomo56@DESKTOP-CEV4SBD.localdomain), Dmitry Kireev (dmitry@hazelops.com),
Fabrizio Ferri-Benedetti (fferribenedetti@splunk.com), Martin Hellspong (martin.hellspong@factor10.com),
Matthias Streidel (matthias.streidel@senacor.com), S.M.A. Djawadi (initials-only first name).

## Name fixes
"洪健翔 Hung, Chien-Hsiang" → Chien-Hsiang Hung (CJK + comma-surname, fixed to western order).

## Learnings
- **hexo-theme-stellar is effectively solo/squash-merged** — 6 authors at depth 200 despite ~5K stars. Skip.
- **hugo-coder (luizdepra) is a high-yield untapped pool** (102 authors) — was NOT in batch6's next-targets, added as bonus and delivered.
- **astro-theme-cactus correct org is `chrismwilliams`, NOT `chimame`** (batch6 note had wrong org). Verified via ls-remote.
- **hexo-theme-async: no reachable repo** at xaoxuu/ or Malania/ (both ls-remote FAIL). Skip.
- **hugo-theme-loveit correct org is `dillonzq/LoveIt`, NOT `dovechen/loveit`** (ls-remote FAIL). Verified.

## Next targets (not yet scanned)
TryGhost/Journal, TryGhost/Source, TryGhost/Ruby (thin — 11-14 authors each, Ghost-team/company-heavy; low priority).
pages-themes/cayman + pages-themes/midnight (GitHub Pages themes — GitHub-maintained, likely low yield).
More Hugo themes: hugo-theme-dream done, hugo-coder done — try hugo-theme-stack (CaiJimmy, done R-series? verify), hugo-bearblog, hugo-tanka, hugo-theme-fuji.
More Hexo themes: hexo-theme-butterfly (auth-gated, skip), hexo-theme-yilia done, hexo-theme-matery done, hexo-theme-cactus done, hexo-theme-stellar thin, hexo-theme-next done, hexo-theme-icarus done, hexo-theme-landscape done.
Astro: astro-paper done, astrowind done, astro-theme-cactus done — try satnaing/astro-paper (done) → try astro-blog-starter ecosystems.
