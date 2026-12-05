# Session 2026-08-25 — sphinx + Ghost core + frontier re-scan

## Repos scanned (10, all --depth=200)
TryGhost/Ghost, TryGhost/Casper, markedjs/marked, remarkjs/remark, sphinx-doc/sphinx,
asciidoctor/asciidoctor, typst/typst, outline/outline, gollum/gollum, showdownjs/showdown.

## Result
340 raw unique authors → 151 after bot/company/handle filter → 54 curated → **13 net-new**
after DB dupe-check. DB IDs: 267302949–267302961. Source='blog-scout', tags={blogger}, status='new'.

## Net-new breakdown
- sphinx-doc/sphinx: 6 net-new (Will Lachance, Akihiro Takizawa, Harmen Stoppels,
  Randolf Scholz, Matthias Geier, Tamika Nomara) — **NEW repo, was a gap in Aug 13 batch**
  (that batch did 'unified' instead of sphinx). Personal-email-rich Python docs pool.
- TryGhost/Ghost core: 1 net-new (Sanja Ruzic) — **NEW repo** (only Casper done Aug 17).
- TryGhost/Casper re-scan: 2 net-new (Daniel Lockyer, Sanne de Vries) — post-Aug-17 commits.
- typst re-scan: 2 (Leonhard Masche, Ian Wrzesinski).
- remark re-scan: 1 (Luo Jiyin).
- showdown re-scan: 1 (Tim Marinin).

## Lessons
1. **sphinx-doc/sphinx is a real gap** — Python docs ecosystem, large personal-email pool.
   Worth --depth=300 next time. sphinx extensions (readthedocs/sphinx_rtd_theme,
   sphinxcontrib-*) are untapped.
2. **Re-scan trickle:** previously-harvested repos (remark/marked/typst/gollum/showdown/Casper
   all done Aug 13/17) yield only 1-2 net-new each from post-harvest commits — low priority
   vs fresh repos, but not zero. A cheap --depth=200 re-pull catches stragglers.
3. **RETURNING id pitfall re-hit:** `psql -t -A -c "INSERT ... RETURNING id"` emits the id AND
   the `INSERT 0 1` tag on separate lines (e.g. `267302949\nINSERT 0 1`). Parse first line only,
   or recover id by `SELECT id ... WHERE first_name=... AND last_name=... AND source='blog-scout'`.
   People get inserted even when the email step bails — recover-by-name is the safe fix.
4. outline/outline was thin (6 authors, 1 net-new Roy Lenferink) — small core team, low yield.
5. Company-email density high in this niche: google.com, sony.com, twilio.com, canonical.org,
   *.edu (oregonstate/gvsu/uncc/kuleuven), affirm.com, hilscher.com, set.de, tettra.co — all filtered.
6. Handle-like names dropped: "Futago-za Ryuu" (anime handle), "Rastislav ₡ORE" (unicode artifact),
   "Columbus Labs" (company). Misattributions dropped: Weyland Swart<kevin@...>,
   Mikhail Panichev<denis.invader@...>, Kai Hao<kevin830726@...>.
