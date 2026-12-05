# Cycle 138 — Sep 02 2026 (cron)

**Net-new:** 9 inserted, 6 clean + 3 flagged `bad` (post-insert review).
**Total options-scout people:** 2,909 → 2,918 (9 inserted).

## Method
- Window `pushed:>2026-09-02T03:00:00Z` (past cycle 137's ~02:51 UTC run), 19 angles, sort=updated.
- 92 fresh repos → 46 raw candidates → shallow clone (`--depth 1`) + profile-name recovery.
- `drain_netnew_reserves.py` → `fresh=20 inserting=9`.

## Clean inserts (6)
| id | Name | Email | Repo | Relevance |
|----|------|-------|------|-----------|
| 287030050 | Nagesh Madaram | nagesh.madaram@gmail.com | nageshmadaram/sterling | Universal crypto options paper-trading platform (FastAPI+React, 4 exchange adapters) |
| 287030051 | Tapas Kumar Pahar | tapaspahar@gmail.com | tapaspahar/TPS-AI-Trading-Assistant | AI trading assistant for Indian options traders |
| 287030053 | Olya Ksenova | ol2ksenova@gmail.com | ol1ak5/Drawdown-Guard | AI agent enforcing downside limits via options-overlay strategy |
| 287030054 | Xin Huey Wong | xinhuey.wong@gmail.com | xinhuey/trimodel-options-engine | 3-method European options pricing + Greeks + payoff viz |
| 287030055 | Lalit Karthik | karthikeyanlalit05@gmail.com | lalitkarthik/delta-exchange-payoff | Option chain + payoff analysis for Delta Exchange crypto options |
| 287030056 | Yizheng (Andy) Lu | yizhenglu03@gmail.com | AndyLu-web03/Oxford_Dissertation | Oxford MSc Mathematical & Computational Finance dissertation |

## Flagged `bad` (3) — post-insert review
| id | Name | Email | Repo | Reason |
|----|------|-------|------|--------|
| 287030052 | Devang Garg | garg.d@vitti.capital | Vitti-Capital-Tech/XAUT-Options | Corporate trading-firm domain (vitti.capital) — repo IS options-relevant, but policy blocks corporate firm emails |
| 287030057 | Drashti Vadukul | dhvadukul06@gmail.com | Drashti-Vadukul/UnitFlow-Converter | FALSE POSITIVE — "multiple conversion options" matched whitelist; it's a Tkinter unit/currency converter |
| 287030058 | Abdullah Dev | abdullah.dev0101@gmail.com | abdullah-dev010/ai-crytpo-advisor | FALSE POSITIVE — "recommend best crypto options" = coin-picking by risk level, not options contracts |

## 🔴 BUG FOUND — profile-lookup wrong-person attribution
The shallow-clone harvest script (cycle132/cycle138 pattern) does `profile_name(name)` where
`name` is the **git author name** (from `git log -1 --format=%an`), NOT the repo owner handle.
For single-token git names that are REAL first names rather than handles — `Olya`, `Sam`, `Anam`,
`Daan`, `Utku` — `GET /users/{name}` finds an **unrelated GitHub user** whose *login* coincidentally
matches that common name, and their profile `name` field is wrongly attributed as the prospect's surname.

Concrete case: `ol1ak5/Drawdown-Guard` git author = `Olya` <ol2ksenova@gmail.com>. The script called
`GET /users/Olya`, which returned a *different* user's profile name "Olya Smirnova", so the insert was
`Olya Smirnova`. The email local-part `ol2ksenova` actually contains the surname token **`ksenova`**
(→ "Olya Ksenova"). Fixed manually: `UPDATE ... SET last_name='Ksenova'`.

**Fix path:** only call `profile_name()` when the git name looks like a *handle* (all-lowercase,
no-vowel, has-digits, or matches the repo owner login), never for a plausible human first name.
Better: look up the **repo owner** handle (`repos/{full}` → `owner.login`) when recovering names,
not the git author name. The repo owner is the correct GitHub identity to query for a profile name.

## Blocklist/domain additions (drain script)
- `BLOCKED_DOMAINS` += `vitti.capital` (corporate trading firm — cycle 137's note was aspirational, now actually applied).
- `is_repo_relevant` blacklist += `"conversion option"`, `"conversion options"` (unit-converter false positive).
- `is_repo_relevant` blacklist += `"crypto advisor"`, `"crypto-advisor"`, `"crypto option for"` (coin-recommendation false positive).

## Pool saturation (unchanged)
92 fresh repos → 46 raw → 20 fresh emails → 9 inserted (19.5% of fresh) → 6 clean after review.
Same pattern as cycles 134–137: single-digit net-new, dominated by solo-dev shallow-clone candidates.
