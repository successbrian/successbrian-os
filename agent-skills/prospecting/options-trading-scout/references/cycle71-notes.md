# Cycle 71 (Aug 24, 2026) — Spread-strategy angles (fresh)

**Result: 14 clean net-new** (DB people 1451 → 1465, emails 1427 → 1441).

Reserve files (`/tmp/cycle69_netnew.json`, `/tmp/cycle66_netnew_reserves.json`) were STALE —
spot-checked emails already in DB. Pivoted to fresh GitHub search.

10 spread/income angles (`credit spread options`, `diagonal spread options`,
`calendar spread options`, `iron butterfly options`, `collar strategy options`,
`naked put options`, `options screener`, `options income trading`,
`buy write options`, `iron condor options`) × p1+p2 → **137 unique repos** →
clone `--depth 100` → 42 candidates after filters → 29 net-new after email+name dedup →
**14 inserted after post-review** (15 rejected as garbage/false-positive).

## 14 inserted
Sathvik Murthy, Connor Curtin, Alan Berdikulov, Maks Emelyanov, Milosz Wach,
Jihan Li, Ayon Dey, Ryan Kahrimanian, Yevhenii Kozakevych, Sam Pyankov,
Yong-Shin Jiang (csueastbay.edu), Erich Reich, Robert Lancer, Simon Severino.

## 15 rejected on post-review (garbage that slipped past script filters)
- **Machine-hostname emails (NEW filter):** `chris@macbook-pro-16.terrordome`,
  `laurinrodacker@macbookpro.fritz.box` — git configs defaulting to `user@hostname`.
  Add heuristic: reject emails whose domain has no `.` TLD AND contains `-`/`box`/`.terrordome`/
  `.fritz.box`/`.home`/`.local` hostname patterns.
- **Handle names + corp domains:** "Trading Ceo" <trading_ceo@techvibe.cloud>,
  "Claude Code" <code@anthropic.com> (Claude Code CLI bot), "Your Name" <your.email@gmail.com>,
  "Axel Schneider" <axel.schneider@customer-success.com> (corp domain).
- **Name/email mismatch (binary-options bot pattern):** "Jia Yi" <orlando_koh@hotmail.com>,
  "Mohammad Nazari" <javadhonom@gmail.com>.
- **Clearly-unrelated false positives (search-token collisions):** Mugdha Sonawane
  (peer-review website), Valgard Trontheim (Crusader Kings mod), Gaurang Khatavkar
  (letterboxd picker), Sunil Prasad (corporate shipping system).
- **Batch-internal name dup:** Sam Pyankov appeared with both sepy97@gmail.com AND
  spyankov@apple.com — inserted gmail only, dropped the corp (apple.com) second email.

## Lesson
Spread-strategy angles are productive but carry a higher false-positive rate from
search-token collisions ("spread"/"calendar"/"collar" match non-trading repos) and
machine-hostname git emails. ~35% post-review rejection rate. The clean yield is
concentrated in repos whose NAMES are self-evidently options-related
(Options-Flow, options-telemetry, calendarSpreadTrading, OptionsScreener, ThetaDesk-Agent).

## Next cycle recommendations
- Add machine-hostname email heuristic (domain lacks `.tld`, or matches hostname patterns).
- Rotate to quant p3+ (local-vol/heston/sabr/short-rate) — retail spread angles now ~35% garbage.
- Consider `covered call` / `wheel` p3+ and `option chain` / `options backtest` / `spx options`
  as fresh retail angles.
- Verify a fresh reserve file is actually undrained BEFORE draining (spot-check 3-4 emails
  against `people.emails` IN()).
