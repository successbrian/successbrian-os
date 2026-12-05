# Cycle 130 — Sep 01 2026 (cron)

## Summary
5 clean prospects added (3 via drain auto-insert, 3 via manual concatenated-local-part recovery, 1 false positive flagged bad). Total options-scout people: 2,864 → 2,870.

## Window
- `pushed:>2026-09-01T15:40:00Z` (fresh window after cycle 129's last insert ~15:40 UTC). Ran ~17:34 UTC → ~2h fresh window.

## Inserted (5 clean)
| ID | Name | Email | Repo | Relevance |
|----|------|-------|------|-----------|
| 285030789 | Pedro Sousa | sousaampedro@gmail.com | pmasousa/deep-hedging-pricing-simulator | ML option pricing + deep hedging (PyTorch, Greeks to 1e-10) |
| 285030790 | Moschopoulos Stylianos | stylianos_moschopoulos@outlook.com | stuzzoSE/LSMC-engine | American option pricing (LSM, GARCH/IV, QMC, Greeks) |
| 285031048 | William Hodge | williamjhodge@icloud.com | williamjhodge/Black-Scholes-PINN | PINN for Black-Scholes PDE vs closed-form |
| 285031049 | Asjad Paracha | asjadparacha@gmail.com | Asjadp/covered-calls-screener | covered calls screener |
| 285031050 | Jauris Mousa | jaurismousa@gmail.com | jouriis/pricer-black-scholes | Black-Scholes pricer |

## Flagged bad (1)
- 285030791 **Muhammad Hannan Faisal** <hannanfaisal0507@gmail.com> — `m-hannanfaisal/wantlist`.
  "A universal wishlist … discover better **buying options**" matched the `option` whitelist token
  (shopping sense, not options trading). Flagged `status='bad'`; added `buying option` /
  `buying options` to the `is_repo_relevant` blacklist.

## Notes
- **Concatenated-local-part recovery (cycle 122 pattern) hit 3 more.** All solo fresh repos whose
  git name is the bare handle, profile `name`=null, but the email local-part is a clean first+last
  concatenation: `williamjhodge`→"William Hodge", `asjadparacha`→"Asjad Paracha",
  `jaurismousa`→"Jauris Mousa".
- **`Jauris Mousa` is lower-confidence.** Local-part `jaurismousa` splits `jauris`+`mousa`
  (Mousa = clear Arabic surname; corroborated by handle `jouriis`). Not initials-only nor a
  nickname, so recovered rather than skipped — flag for enrichment to confirm surname spelling.
- **Joe McCann** <joseph.isaac@gmail.com> (`joemccann/radon`, market-structure reconstruction /
  convex options trades) surfaced via the supplementary sweep but the email was already in DB
  (pid 9736059, pre-existing from another source). Email dedup against `people.emails` remains the
  only reliable net — never assume a "new" name means a new person.
- **Bot/brand accounts still dominate the fresh window** (again): `github-actions[bot]`,
  `@dev.null`, `@users.noreply.github.com`, `bot@theta-engine`, `actions@github.com`,
  `your-github-email@example.com`, `.local` hostnames — all filtered.
- **Core rate-limit gotcha:** when `core` hits 0/60, `/users/{login}` and `/repos/{x}` return a
  JSON error object whose fields (`description`, `topics`, `name`, `bio`) read as `None` — NOT a
  raised `HTTPError`. A dict of all-None fields means "rate-limited", not "empty repo". Detect by
  checking the response has a `"message"` key before reading fields. Search quota (10/min) is
  separate and stays available even when core is exhausted; git clone is always API-free.

## Supplementary sweep
8 more angles (`0dte`, `gamma exposure`, `max pain`, `option flow`, `tastytrade`, `credit spread`,
`covered call`, `options pricing`) → 22 candidates, nearly all overlap with the primary sweep
(same fresh window). Only net-new: `joemccann/radon` (already in DB) and
`Shannonhomeward768/gammagrid` (skipped — SEO-content README + `onlineexport013@gmail.com`
burner-looking email + "Shannon Homeward" name is a handle guess). Confirms the fresh window is
nearly fully harvested by the primary 10-angle sweep; supplementary sweeps add little.
