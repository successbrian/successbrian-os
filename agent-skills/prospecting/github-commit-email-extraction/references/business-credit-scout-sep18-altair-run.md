# Business Credit Scout — Sep 18, 2026 (Altair Run)

## Session Summary
10 new business credit prospects via HN Show HN + GitHub commits and GitHub repo contributor mining. 6 enriched within minutes by pipeline.

## Source Status
- Reddit: ❌ DEAD (403 IP-blocked)
- Twitter: ❌ DEAD (401 no bearer token)
- HN Algolia comment search: SATURATED (0/19 query sets)
- HN Firebase about-field: ~0% yield (was ~5% early Sep 18 — now saturated)
- GitHub search/commits on HN Show HN founders: ✅ PRIMARY (23% yield, 7/30 checked)
- GitHub repo contributor mining: ✅ VALIDATED (15 candidates → 10 usable)

## New Prospects (10)
| Name | Email | Source | Status |
|------|-------|--------|--------|
| Nic Kassis | nic.kassis@gmail.com | HN about-field (nkassis) | enriched |
| Hailey Zhou | haileyzhou1989@gmail.com | HN Show HN (haileyzhou) | enriched |
| Johan Legrand | johan@sync-in.com | HN Show HN (johaven) | enriched |
| Collins Ruto | borecollins@gmail.com | GitHub repo (usage_credits) | enriched |
| Eamon Zhang | zhang.eamon@hotmail.com | GitHub repo (digoal/blog) | enriched |
| Cole Robertson | cole@colerobertson.dev | GitHub repo (usage_credits) | enriched |
| Daniel Desposito | daniel.desposito@gmail.com | HN about-field (ddesposito) | new |
| Holger Friedrich | holger@hfriedrich.com | HN Show HN (hfriedrich) | new |
| Red Indian | redindian75@gmail.com | HN (redindian75) | new |
| Oak Ninja | oakninja@gmail.com | HN (OakNinja) | new |

## Key Findings

### HN about-field saturated
80+ HN authors checked via Firebase → 0% yield (except 1 already-in-DB email from earlier run). **No longer a reliable source.** Downgrade from PRIMARY to avoid.

### GitHub repo contributor mining validated for business credit
Topic searches: `business credit stars:>50`, `small business loan stars:>20`, `credit building stars:>20`, `business financing stars:>20`, `business loan app stars:>30`. Found 15+ candidates across `usage_credits`, `skorecard`, `dotreasury`, `blog` repos. Quality filter rejects: Chinese providers (qq.com, 126.com), corporate/role-based (@onilab, @opensquare.network), and generic domains.

### HN Show HN + GitHub commits: 23% yield (down from 28% Sep 17)
Consistent with saturation trend. Still the highest-yield working channel when social platforms are blocked.

## Rate Limits Observed
- GitHub search/commits API: 10 req/min unauthenticated. 403 = rate limited, stop immediately.
- 4s sleep between GitHub checks viable for bulk operations (vs recommended 7s). Saves ~50% time when not rate-limited.
- HN Firebase about-field: ~1s between checks, no rate limit.

## Quality Domain Filters (confirmed)
Reject: qq.com, 126.com, onilab.com, opensquare.network, .dev, .edu.tw, .lan, corporate/role-based (@webmaster, @admin, @info, @contact, @support, @hello)
Accept: personal domains (gmail, outlook, yahoo, hotmail, proton, etc.), company domains with real personal names