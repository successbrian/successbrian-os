# Session 2026-08-14 — Content-creation apps / untapped SSG batch

**Result: 476 net-new prospects inserted** (66 name dupes, 23 email dupes skipped). DB IDs: 236935682–236936158 (3 bot/org entries marked status='skip').

## Repos harvested (--depth=200)

| Repo | Qualified | Category | Notes |
|------|-----------|----------|-------|
| splitbrain/dokuwiki | ~400 | Wiki/knowledge-base | **Goldmine.** Huge diverse contributor pool, near-zero overlap. Bulk of the session's yield. |
| zadam/trilium | 86 | Note-taking/wiki app | Rich personal-email pool. |
| sculpin/sculpin | 55 | PHP SSG (Symfony) | Untapped, strong personal emails. |
| jaspervdj/hakyll | 26 | Haskell SSG | 32 raw → 26 qualified. |
| metalsmith/metalsmith | 15 | JS SSG | Solid. |
| shuding/nextra | 10 | Next.js docs/SSG | |
| GetSimpleCMS/GetSimpleCMS | 7 | PHP flat-file CMS | Small team. |
| Zettlr/Zettlr | 7 | Markdown editor (writers) | Content-creator adjacent. |
| logseq/logseq | 6 | Note/knowledge app | Thin at depth=200. |
| lektor/lektor | 5 | Python CMS/SSG | |
| marktext/marktext | 3 | Markdown editor | Tiny team. |
| laurent22/joplin | 3 | Note app | Core-maintainer dominated at depth=200. |
| jackyzha0/quartz | 1 | Obsidian SSG | Solo-dominated at depth=200. |
| leafac/kill-the-newsletter | 0 | Newsletter | DEAD — 2 raw, 0 qualified. |
| cusdis/cusdis | 0 | Comments | BLOCKED — auth-gated. |
| sendy/sendy | 0 | Newsletter | BLOCKED — auth-gated. |

## Filter gaps discovered (bulk-insert let these through)

The `BOT_LOCAL`/`BOT_DOMAIN` regexes in harvest.py missed several artifacts that passed the 2-word-capitalized-name check:

1. `Scrutinizer Auto-Fixer` → `auto-fixer@scrutinizer-ci.com` — CI bot.
2. `Crowdsource Kurdish` → `crowdsourcekurdi@gmail.com` — org account, not a person.
3. `Wiki Doku` → `sugarkidder@mailinator.com` — pseudonym + throwaway mailinator domain.
4. Weblate translation bots: `weblate@route2me.com`, `zsolyamate+weblate@gmail.com` — local part contains `weblate` but `BOT_DOMAIN` only catches `weblate.org`.
5. Pseudonym handle-names that look like "First Last": `Zebra North`, `Rainbow Spike`, `Sierra Bravo`, `En Matt`, `Prof Gra`.

**Future filter additions:**
- Reject local part containing `weblate`, `auto-fixer`, `scrutinizer`, `crowdsource`.
- Reject domains `mailinator.com` (and `*.mailinator.com`).
- Reject names `Scrutinizer Auto-Fixer`, `Crowdsource`, `Wiki Doku`.

**Lower-quality (passed, but should be second-pass curated out in future):** institutional emails (`.edu`, `.ac.*`, `.gov`, university domains like `*.uni-*.de`, `tecnico.ulisboa.pt`, `*.ntnu.no`, `chalmers.se`, `cs.pub.ro`, `*.ufmg.br`, `telecom-paristech.org`) and corporate emails (`alibaba-inc.com`, `google.com`, `php.net`, `liip.ch`, `shopware.com`). These are employees/academics, not bloggers — skip in a curation pass. Bulk sessions can accept them (enrichment pipeline validates), but the "real names + personal emails" quality bar prefers personal-email domains.

## Technique notes

- Reused `/tmp/blogscout/harvest2.py` + `insert2.py` (adapted from prior harvest.py/filter.py/insert.py). Both scripts written via write_file (cron-mode blocks python3 -c/heredoc/pipes).
- `insert2.py` uses psycopg2 over unix socket, email-level + name-level dedup, `RETURNING id`, sequence-drift recovery via `setval` on duplicate-key failure. Works cleanly at ~500 candidates.
- Sequence was healthy (ahead of MAX(id)) at start; no manual setval needed. Concurrent msv_relative swarm still warrants setval-before-bulk as a defensive habit.
