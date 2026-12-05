# Options Scout Cycle — Sep 19 2026

## Source Status (Verified)
| Channel | Status | Detail |
|---------|--------|--------|
| Reddit r/options / r/thetagang | BLOCKED | Cloudflare JS challenge; browser-verified |
| Twitter/X | BLOCKED | Login wall redirect; browser-verified |
| YouTube | DEAD | API quota exhausted (429); channel pages only |
| HN Algolia story search | SUPPLEMENTARY | 49 options-relevant authors; ~8 genuine founders, most contactless |
| HN Algolia /users/{user} | BROKEN | Returns HTML form, not JSON |
| HN Firebase /v0/user/{user} | 100% empty | about=null, email= for ALL tested options founders |
| GitHub API | 60/60 | Fresh rate limit reset |
| Git clone | PRIMARY | Zero API cost; primary email extraction method |

## Net-New Prospects (Sep 19 2026)
| Name | Email | Source | PID |
|------|-------|--------|-----|
| Evdubs | evdubs@gmail.com | HN Show HN + GitHub commits | 290782451 |
| Melenaboija | melenaboija@gmail.com | HN Show HN + about field | 290782458 |
| Hitoshi Harada | hitoshi@alpaca.markets | umitanuki/alpaca-colab | 290782557 |
| Brian Dowling | bjd-dev@simplicity.net | umitanuki/alpaca-colab | 290782558 |
| Hitoshi Harada | umi.tanuki@gmail.com | umitanuki/alpaca-colab (personal) | 290782559 |

## Key Findings
- HN Algolia /api/v1/users/{username} returns HTML form (NOT JSON) for many usernames. Treat as broken.
- search/commits?q=author:HANDLE returns HTTP 422 for ALL HN handles (Sep 19+). Use compound queries.
- HN about-field email extraction yields 0% at mature scale.
- umitanuki/alpaca-colab is high-yield for options/algo trading contacts.