# Blog-scout session — Aug 18/19 (Hugo themes batch 2)

## Result
49 net-new prospects inserted (source='blog-scout', tag='blogger'), DB id range 238052396–238052444.
7 email dupes + 12 name dupes skipped (mostly SSG/CMS/headless-CMS overlap from prior harvests).

## Repos harvested this run (6 working / 6 failed)
| Repo | Qualified | Net-new |
|------|-----------|---------|
| panr/hugo-theme-hello-friend | 32 | 21 |
| mitrichius/hugo-theme-anubis | 23 | 16 |
| monkeyWzr/hugo-theme-cactus | 11 | 8 |
| gethugothemes/dot-hugo | 13 | 6 |
| theNewDynamic/gohugo-theme-ananke | 3 | 0 (all dupes) |
| thegeeklab/hugo-geekdoc | 2 | 0 (all dupes) |

## gethugothemes/* is now largely auth-gated / renamed
These all returned `could not read Username for 'https://github.com'` (repo gone → git prompts for creds):
reader, meghna, hargo, bookshelf, godocs, northendlab. Only `dot-hugo` still resolves. The org has
clearly renamed/archived most repos. Do NOT spend a run retrying them; verify a repo exists via
`git ls-remote` (or GitHub API) before cloning.

## Saturation signals (theNewDynamic + geeklab)
gohugo-theme-ananke and hugo-geekdoc are DONE — their core maintainers (Patrick Kollitsch, Joe
Mooring, Patrick Näf, Mats Estensen) were already in DB from earlier SSG/Hugo harvests.

## Remaining Hugo theme targets (verified UNHARVESTED as of this run)
- hugo-theme-hello-friend at --depth=300 (only 200 used; deeper = more forks)
- hugo-theme-cactus alt forks (e.g. digitalcraftsman/hugo-cactus-theme, vjeantet/hugo-theme-casper)
- TryGhost theme variants: Ruby, Dawn, Source (Attila retry via mirror github.com/zhaohuabing/… or API)
- gethugothemes remaining live repos (check `git ls-remote https://github.com/gethugothemes/<repo>.git`)
- theNewDynamic/* beyond ananke (gohugo-theme-styleguide, gohugo-site)

## Curation notes this run
- Company/org emails dropped: traveloka.com, lemundo.de, ultimatesoftware.com, elastisys.com,
  campus.fct.unl.pt, urbanonline.de, quechoisir.org, ef.com, unicef.org (x2).
- Role accounts dropped: rubel.themefisher@gmail.com, istiak.themefisher@gmail.com,
  themefisher.dev@gmail.com.
- Name normalization: "Bruno BELANYI"→Belanyi, "Finn M Glas"→Finn Glas, "Kyle J. Kemp"→Kyle Kemp,
  "Huabing (Robin) Zhao"-style parentheticals already handled in harvest script (clean_name).
- Multi-email maintainers collapsed to one personal email: Dmitry Kolosov (me@mitrich.me),
  Patrick Kollitsch (patrick@davids-neighbour.com), Agung Pratama (gmail, not traveloka),
  Ashish Ranjan (pm.me, not protonmail).
