# Blog Scout — Batch 9 (Aug 21, 2026, cron)

## Result
64 net-new prospects inserted (DB IDs 245883434–245883503). All real name + personal/domain email.

## Repos harvested (7, all cloned clean, no auth-gates)
| Repo | Raw authors | Notes |
|------|-------------|-------|
| vercel/commerce | 80 | **Monetization/payments starter (Stripe)** — richest pool, HIGH value |
| vercel/platforms | 42 | Multi-tenant platform starter — monetization |
| Thinkmill/keystatic | 29 | Fresh CMS (Markdoc-based) — **correct org is `Thinkmill`, NOT `keystatic`** |
| sveltia/sveltia-cms | 19 | Fresh CMS (Decap successor) — **correct org is `sveltia`, NOT `sveltia-cms`** |
| amzrk2/hugo-theme-fuji | 27 | Hugo theme |
| janraasch/hugo-bearblog | 13 | Hugo theme |
| nanxstats/hugo-tanka | 4 | Hugo theme — thin |

## Funnel
95 raw candidates (after name/email filter) → 71 net-new (DB-deduped) → 64 after final curation.

## Curation drops (company emails + junk/placeholder)
- Florian Schwarzmeier (@spryker.com), Andrea Barani (@vubai.com), Netanel Gilad (@wix.com),
  Rohit Mistry (@righteous.ai), Timothy Vieregge (@voltus.co) — company domains.
- Roman Chursanov (authfailed@gmail.com) — placeholder local-part.
- Joan Mz Linux (hola@112books.eu) — "Linux" surname + role email on company domain.

## Learnings
- **vercel/commerce + vercel/platforms are a strong NEW category** (monetization/payments starters) —
  rich contributor pool, high personal-email rate, low dupe. Continue: vercel/nextjs-subscription-payments (done batch8).
- **keystatic + sveltia-cms org corrections confirmed** — `Thinkmill/keystatic` and `sveltia/sveltia-cms`
  (the hyphenated org names both `ls-remote` FAIL with "could not read Username", identical to auth-gates).
- `nanxstats/hugo-tanka` is thin (4 authors) — solo/small Hugo theme. Deprioritize similar tiny themes.

## Next targets (not yet scanned)
- Monetization/payments: vercel/edge-functions, vercel/examples, stripe-samples/nextjs-typescript-react-stripe-js
- CMS (fresh): Thinkmill/keystatic done, sveltia done — try TinaCMS (done R-series), 
  prose/prose (new), getgrav/grav (done R-series? verify depth=200)
- Hugo themes: hugo-theme-fuji done, hugo-bearblog done, hugo-tanka thin — try hugo-theme-diary
  (amazingrise), hugo-theme-cleanwhite (done), hugo-theme-introduction
- Blog starters: gatsby-starter-blog (done R-series? verify), 11ty/eleventy-starter (NO repo — skip)
