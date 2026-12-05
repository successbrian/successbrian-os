# Cycle Aug 28 — Bank #51 (IDs 272020006–272042308)

## Sources
- HN Algolia `curl` API (NOT `web_extract` — SearXNG backend rejects API URLs)
- Phrase queries: `my email is`, `reach me at`, `email me at` — all with `tags=comment`, `numericFilters=created_at_i>1672531200`
- Intent queries: `how to get business credit`, `building business credit`, `business credit card recommendations`, `need business loan`, `funding my startup`, `raise capital small business`, `llc business credit`, `eidl loan business`, `nav business credit`, `divvy business credit`

## 10 Prospects Added

| HN Handle | Name | Email | Context | Tags |
|---|---|---|---|---|
| chipweinberger | Chip Weinberger | chip@chipweinberger.com | Hardware founder, 2,500 MIDI recorders sold | founder, hardware |
| aboova1 | Andrew Boova | andrew@briefwell.ai | Briefwell.ai — AI research briefwell | founder, ai-startup |
| alicepfulton | Alice Fulton | alice@carolinacloud.com | Carolina Cloud — CPU cloud for ML/research | founder, cloud-computing |
| ieuanking | Ieuan | ieuan@ubik.studio | Ubik.ai — research AI environment | founder, ai-research |
| fkilaiwi | Faisal Ilaiwi | faisal@intunedhq.com | YC S22 — Intuned browser automation | founder, yc-s22, browser-automation |
| GeorgeCurtis | George Curtis | george@helix-db.com | HelixDB — graph DB on object storage | founder, graph-database |
| 1vuio0pswjnm7 | Ed | ed@ezpr.com | Newsletter owner, 84K subscribers | newsletter-owner, 84k-subscribers |
| l2labs | Andrew | andrew@l2labs.ai | L2 Labs — applied AI lab, Cornell/NYU | founder, ai-lab, applied-ai |
| plever | Peter Lever | peter.lever@comvex.ai | Comvex — healthcare RCM, funded | founder, healthcare-rcm, revenue-cycle |
| huntaub | Heath | hleath@archil.com | Archil — distributed block storage | founder, archil |

## Rejections

### Corporate/Enterprise (SKIP_DOMAINS)
- `@adyen.com` — Eric Amemiya (Adyen employee)
- `@getgrist.com` — Anais Conceicao (Grist CEO — corporate)
- `@fastmail.com` — dprkh (no real-name, FastMail is a service domain)

### Role-Based Local Parts (BAD_LOCAL)
- `careers@`, `team@`, `info@`, `support@`, `jobs@`, `noreply@`, `hello@` (skip only on known-corporate domains)
- `hn@sepositus.com` — SimpleLogin alias, not a real contact

### GitHub Names Resolved This Cycle
- `aboova1` → Andrew Boova (confirmed via GitHub API `GET /users/aboova1`)
- `fkilaiwi` → Faisal Ilaiwi (confirmed via GitHub API)
- `ieuanking` → no name field (only handle)
- `huntaub` → no name field (only handle)

## Key Technique: HN Algolia via `curl`

`web_extract` with SearXNG backend does NOT work for API URLs — always use `curl` from terminal:

```bash
curl -s "https://hn.algolia.com/api/v1/search?query=my%20email%20is&tags=comment&numericFilters=created_at_i%3E1672531200&hitsPerPage=50"
```

`%3E` = URL-encoded `>` for the `created_at_i` numeric filter.

## Stats
- Prospects scanned: ~150 HN comments across 3 phrase queries
- Clean prospects: 10
- DB total (credit-scout): 8,132 rows
