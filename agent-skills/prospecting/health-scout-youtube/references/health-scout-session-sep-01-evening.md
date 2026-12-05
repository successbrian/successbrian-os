# Health Scout — Sep 1, 2026 evening cron (GitHub-only)

## Outcome
- 8 rows inserted, 1 garbage row deleted → **7 net clean leads** (2131 → 2138 health-scout total).
- Channel: GitHub commit search only. Reddit/Twitter/health forums network-blocked (verified live); Apple Podcasts saturated (27+ terms exhausted).
- Script: `cron/health_scout_sep1_evening.py` (rate-limit-safe, explicit `noreply.github.com`/`users.noreply` filter in `search_github_commits`).

## Fresh GitHub queries used (18, not in prior extra_data->>'search_term')
insulin calculator, carb counting, a1c calculator, glucose chart, ozempic,
semaglutide tracker, glp-1 tracker, weight loss tracker, inflammation diet,
autoimmune tracker, fasting glucose, keto tracker, glucose widget, cgm ios,
blood glucose swift, insulin resistance, metabolic tracker, hypoglycemia

## Clean leads (7, all name↔email verified, real personal emails)
| name | email | github | term |
|---|---|---|---|
| Naomi Nyama | nyamanaomi38@gmail.com | Naomi-Nyama | insulin calculator |
| Tom Drkos | tom.drkos@seznam.cz | Drking262 | carb counting |
| Blink Renato | blink.renato@gmail.com | montinho-personal | ozempic |
| Jan Krajniewski | jan.krajniewski@googlemail.com | jkra237 | weight loss tracker |
| Elsie Tavengwa | elsie.tavengwa@gmail.com | Gitgirlels | inflammation diet |
| Lukas Helsinge | lukas.helsinge@gmail.com | luas0002 | glucose widget |
| Ezequiel Lares | ezequiel.lares@outlook.com | ELares | metabolic tracker |

## Garbage caught this run
- `Ajithjagadish Svg` — login `ajithjagadish-svg`; `name_from_login` split on `-` → last name `Svg` (file-ext token). Deleted in FK-safe order (tasks → emails → people; 0 tasks referenced). Root cause fixed by adding `svg` + other tech terms to NAME_STOP.
- Pre-existing (not from this run): `Not Fb` (login `not-fb`), `Ouroboros Chrysopoeia`. Added `Not ` + `Ouroboros` to the `bad` prefix list in `clean_name`.

## Secondary rate limit observation
HTTP 403 on `blood glucose swift`, `insulin resistance`, `hypoglycemia` (queries ~15-17) even though `X-RateLimit-Remaining` still showed 8-9 on the `search` resource. Practical ceiling ≈ 13-14 commit-search queries per unauthenticated run. Space queries 9s apart; treat 403 as a graceful stop.

## Verification pattern (reusable)
No canonical test/lint/build target exists for these cron scripts. Ad-hoc verification: import the module via `importlib.util`, assert the validation gates (`clean_name`/`clean_email`/`name_email_match`) against known-good and known-bad cases, driven by a throwaway script created with `tempfile.mkstemp(prefix="hermes-verify-", suffix=".py", dir="/tmp")` then `os.unlink` after. End-to-end proof = live Postgres insert + dedup/reject log lines.
