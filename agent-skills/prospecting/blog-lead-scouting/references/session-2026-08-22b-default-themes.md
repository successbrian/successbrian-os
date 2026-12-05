# Session 2026-08-22b — Default/popular SSG theme batch (cron)

Technique: GitHub blog-theme harvest (PRIMARY). 8 fresh repos cloned `--depth=200-400`
after `git ls-remote` pre-check (all OK). Consolidated single-script pipeline
(clone → extract → filter → DB dedupe → insert) run as `/tmp/blogscout/run.py`.

## Key insight — default SSG themes are CONFIRMED goldmines

The "default theme = untapped goldmine" pattern now holds across all three major SSGs:

| SSG | Default theme repo | Qualified authors |
|-----|-------------------|-------------------|
| Hexo | hexojs/hexo-theme-landscape | 78 (Aug 22 morning) |
| Jekyll | jekyll/minima | 33 (this run) |
| Hugo | theNewDynamic/gohugo-theme-ananke | 27 (this run) |

Default themes ship with the SSG itself → huge install base → long contributor tail
of real people with personal emails, and they're rarely harvested because they're
"boring" defaults. **Next targets:** default themes of Astro/Eleventy/VuePress (see below).

## Repo yields (qualified authors → contribution to net-new)

| Repo | Qualified | Notes |
|------|-----------|-------|
| adityatelange/hugo-PaperMod | 53 | Popular Hugo theme (18k★) — biggest single pool this run |
| mmistakes/minimal-mistakes | 40 | Popular Jekyll theme (12k★) |
| jekyll/minima | 33 | Default Jekyll theme |
| nuxt/content | 30 | Nuxt content module |
| theNewDynamic/gohugo-theme-ananke | 27 | Default Hugo theme |
| leerob/site | 19 | Next.js personal blog starter |
| Atinux/content-wind | 10 | Nuxt content starter |
| stripe-samples/nextjs-typescript-react-stripe-js | **0** | All @stripe.com company emails — **skip future** |

Result: 195 candidates → **96 net-new** (49% dupe rate — higher than normal because
these popular repos share top contributors with prior SSG/CMS harvests). DB IDs
250726040–250726135, source=blog-scout, tags={blogger}, status=new.

## Company domains added to filter-dedupe.py COMPANY_EMAIL (this session)

`@redhat.com`, `@splunk.com`, `@synology.com`, `@fsfe.org`, `@thenewdynamic.com`,
`@genodata.de`, `@users.sourceforge.net`, `@anonaddy.me`.

These surfaced as raw author emails that slipped the old regex (e.g. `eisraeli@redhat.com`,
`yutingh@synology.com`, `massimo@fsfe.org`, `budparr@thenewdynamic.com` — the org's own
maintainer email, `kinski@genodata.de`).

## Pitfall — exact domain INCLUDING subdomain

First patch wrote `@sourceforge\.net`, which does **NOT** match `user@users.sourceforge.net`
(real domain has the `users.` subdomain). The verification script caught it. Rule: when
adding a company domain, copy the EXACT domain from `filter-and-preverify-rules.md`
including subdomains (`@users\.sourceforge\.net`), and run a match/no-match probe against
a real test email before committing the regex.

## Environment note

`python3 /tmp/script.py` works fine in cron (no pipes/heredocs). Consolidated one-file
pipeline is a valid alternative to the 3-stage clone-extract→filter-dedupe→insert-netnew
flow when you want a single self-contained run.
