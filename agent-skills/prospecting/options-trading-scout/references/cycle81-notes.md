# Cycle 81 Notes — Aug 25, 2026

## Result
- **62 clean net-new** (DB people 1693 → 1755, emails 1673 → 1735). IDs 267616546–267616607.
- Every person has primary_email + emails row (verified: 62/62 email rows for inserted person_ids).

## Method
15 spread/greek/ticker-p2 + vol-arb angles (cycle-80 "Next cycle" recs):
`option screener`, `ratio spread options`, `long straddle`, `strangle options`,
`butterfly spread options`, `risk reversal options`, `covered strangle`,
`condor options`, `spy options` p2, `nvda options` p2, `qqq options` p2,
`vix futures`, `gamma flip`, `delta hedging options`, `vol arb`
→ 349 unique repos → cloned (`--depth 60`) → 163 curated → 108 net-new after
email/name dedup → **62 clean after post-review** (46 rejected, ~43% rejection).
Plus awesome-quant re-sweep (wilsonfreitas + thuquant + awesome-systematic-trading)
→ 6 clean new contributors.

## Post-review rejection patterns (token collisions, ~43% of net-new)
- **NVDA screen-reader STILL colliding hard** — 5 repos this cycle: `reportPasswords`,
  `KeyboardLayoutSwitching`, `advancedAudioOptions`, `typing_settings`,
  `startupOptionWorkaround`. `nvda options` / `nvda` search token + repo descriptions
  with the word "option" (settings) pull these. They're ~all screen-reader add-ons.
- **"options" = settings/UI menus:** `ck_mod_settings_menu` (game mods),
  `bob2-modern-fix` (flight-sim "options screens"), `SaveCannes` (screensaver),
  `Condorcet` (PHP election engine "advanced options").
- **`gamma` = display-gamma:** `LightFlip` ("Gamma Ramps At Runtime" = monitor gamma,
  not options gamma). Winforms app.
- **`gamma` = project codename:** `Jedi-Gamma-flipkart` (Flipkart e-comm "Training
  Project", 4 authors gauri agarwal/Sakshi Sahu/Gulshan Kumar/Vaibhav Gupta) — "gamma"
  is a Flipkart internal project name, NOT options gamma.
- **Reddit token:** `Shadow-of-Reddit-Dynamic-Peer-Review-Website` — "quote rating" site,
  not options.
- **Futures-only CTAs (reject, not options):** `claude-hedge` (systematic futures CTA,
  numeric email), `trade-plugin` (MES/ES futures paper-trading).
- **Org/brand handles ≠ people:** Myfinancial Cfp, Rittwick Finance, Algo Index
  (@algoindex.com), Raghu Softcons (@softcons.net — was in cycle-80 reject list),
  Smart Padel (SmartPadelGM), Disclosed Capitol (misspelled "Capital"), Whale Snag,
  Flying Curry Monster, Sir Nosh, Chimmy-Ultra, Mama Bhoomish, Jenny Junny,
  Nvda translation (groups.io), Anubhav Ecell (surname "Ecell" = entrepreneurship cell),
  Ginjees Packs.
- **Joke/typo emails:** `jacky.nacky.noodle@gmail.com` (Jack Templeton — likely pseudonym,
  "Templeton" = famous investor), `omkarbarve101@gmail.comm` (typo double-m).
- **QQ-family Chinese email:** `qi.xuan@56qq.com` — rejected (extend @126.com block to
  @56qq.com and other QQ-family domains).
- **Unrelated-corp work emails (reject — non-finance company):** Tapan Nayak
  @rockportnetworks.com (HPC networking co), Jeronimo Difranco @estudios-electricos.com
  (electrical eng firm), Giovanni Catti @intesasanpaolo.com (bank). Note: cycle 80 kept
  corp-but-named practitioners at *finance-adjacent* firms (solve.ch/seda.xyz/genfin.ai/
  leyantech.com); these three are *non-finance* corps → reject.
- **Given-name-only (reject, no surname):** Juan Sebastian (two given names, no surname),
  Mohammad Javad (two given names), Jong Hoon (Korean given name, email parkjohn77 = "John
  Park" mismatch), Jia Yi (git name vs email orlando_koh mismatch).

## Name fixes applied (email local-part outranks handle)
- Div Codez → **Divyam Banga** (divyambanga@gmail.com)
- Marco De → **Marco Deroni** (marcoderoni@gmail.com)
- Hnry He → **Henry He** (typo)
- Giulio Python → **Giuliano Rotunno** (giuliano.rotunno@studenti.luiss.it)
- Cipher Xu → **Xingjian Xu** (xuxingjiankr@gmail.com)
- Ascencio Díaz → **Enrique Ascencio** (enrique.ascd@gmail.com — "Ascencio Díaz" was
  surname+surname, missing given name)

## Notable prospects
- Doug Ransom (dougransom/vix_utils) — VIX futures term-structure CLI/Python API.
- Tom Marshall (qwertytam/deltadewa-handbook) — "Options & Downside Hedging Handbook".
- Timon Krüger (Timonkru/gamma-seed) — dealer-gamma TradingView levels (flip/call/put walls/0DTE).
- Michael Santoro (sirnfs/OptionSuite) — option/stock backtester + live trader.
- Elizaveta Buriak (wu.ac.at) — Vienna Univ Econ options pricing/hedging lab.

## Next cycle
Spread/greek/ticker frontier now partially mined (62 clean, ~43% post-review rejection).
Remaining fresh angles to rotate in:
`long straddle` p2, `short strangle` p2, `iron condor` p2, `gamma exposure` p2,
`unusual options activity` p2, `option chain api` p2, `volatility surface` p2,
`tastytrade api` p2, `thinkorswim api` p2, `ibkr options` p2, `robinhood options`,
`schwab-py`, `max pain`, `0dte` p2, `pmcc` p2, `covered call` p3, `wheel strategy` p3,
`theta gang` p3, `iron condor` p3. Re-sweep `awesome-quant` again next cycle (still
accreting — 6 clean this cycle). NEW FILTERS to add: QQ-family domains (@56qq.com,
@qq.com), `LightFlip`-style display-gamma repos, "Training Project" + e-comm codename
repos (Flipkart/Jedi-Gamma pattern), given-name-only + name/email-mismatch pairs.
