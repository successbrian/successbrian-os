---
name: sep6-2026-showhn-run-metrics
description: "Sep 6, 2026 Show HN scout run metrics and findings"
---

# Sep 6, 2026 — Show HN Scout Run Metrics

## Script
`scout_credit_showhn.py` (run at 03:27 UTC)

## Results
- **10 prospects inserted** (target: 10) — 100% hit rate
- Runtime: ~925 seconds (~15 min)

## Stats
| Metric | Value |
|--------|-------|
| Show HN queries run | 10 |
| Stories scanned | 450 |
| Founders with GitHub commits | 105 (23%) |
| Inserted | 10 |
| Duplicates (already in DB) | 60 |
| Corporate domains rejected | 2 |
| Bad/unresolvable names | 33 |
| GitHub API rate-limited | 102 |

## Top-converting queries
| Query | Prospects |
|-------|-----------|
| "show hn" indie | 5 |
| "show hn" revenue | 3 |
| "show hn" funding | 2 |
| "show hn" founder | 0 |
| "show hn" bootstrapped | 0 |
| "show hn" solo | 0 |
| "show hn" business | 0 |
| "show hn" startup | 0 |
| "show hn" saas | 0 |
| "show hn" profitable | 0 |

## Prospects found
| Person ID | Name | Email | GitHub |
|-----------|------|-------|--------|
| 288687509 | Jacek Michalowski | michalowskijac@gmail.com | fokdelafons |
| 288687534 | Roman Lemeshov | stack.overflower01@gmail.com | leroman |
| 288687566 | Arif Hossain | arifhossain.mern@gmail.com | devarifhossain |
| 288687636 | John Rush | john@theworldx.com | johnrushx |
| 288687637 | Slaven Ivanov | slaven.ivanov.95@gmail.com | SlavenIvanov |
| 288687638 | John Kanalakis | jkanalakis@msn.com | jkanalakis |
| 288687639 | Caleb Smith | karagenit@outlook.com | karagenit |
| 288687711 | Armin Dervisagic | drv.armin@gmail.com | drvarmin |
| 288687786 | Clyde Smets | clyde.smets@gmail.com | csmets |
| 288687787 | Federico Caccia | federicoagustincaccia@gmail.com | fedecaccia |

## Key finding
clone30 (GitHub repo-cloning with fresh verticals) found **0 prospects** — GitHub search API
returns mostly template/empty repos (0 stars, no valid commit history after shallow clone).
Show HN + GitHub commits API is the reliable method as of Sep 2026.

## Rate limiting
GitHub search/commits API: 10 requests/minute unauthenticated. The script uses `time.sleep(7)`
between author lookups. 102 lookups were rate-limited during this run.

## Total credit-scout records after run
9,141
