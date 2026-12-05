# Forex Scout — Tier 81 (Aug 25, 2026 cron #4, ~17:25 UTC)

Fourth run Aug 25 (~2h after Tier 80 at 15:29). Two-window protocol: fresh today-only canonical
(`created:>2026-08-24` → mt5/xauusd) + the **untapped Jul 2–10 historical gap**
(`created:>2026-07-01` with `sort=created&order=asc` → forex/mt4).

## 🔑 NEW OPERATIONAL REALITY — search rate limit is SHARED with siblings

`/rate_limit` reported SEARCH 10/10 remaining, but the FIRST search already returned
"API rate limit exceeded for 69.180.172.57". Multiple forex-scout siblings run concurrently on the
same IP and burn the 10/min unauthenticated search bucket. `forex` (fresh), `gold` (gap), and
`scalper` (gap) all failed with rate-limit errors after only 4 successful searches. **Mitigation:
front-load the highest-value terms first, and lean on `git clone` (zero API) — once you have any
search results, cloning is unthrottled.** Do not assume search budget is yours alone.

## Terms and outcome

| Term | Window | Result |
|------|--------|--------|
| mt5 | fresh (created:>2026-08-24) | 20 raw → rvchauhan99 (mt5-web+mt5-api), Mifimn, juanjimenez-cmd, andranovia, vasoyaprince14 (.local). |
| xauusd | fresh | 12 raw → mostly Tier 80 dupes; yaxir657 (name/email MISMATCH skip), vasoyaprince14. |
| forex | gap (created:>2026-07-01, order=asc) | 50 raw → @jmp9.com farm dominates (Evangeline668/Clementinemaster/Anastasiamaster all 53-55★ fake), but surfaced real Jul 2-17 devs. |
| mt4 | gap | 50 raw → heavy noise (WLKATA MT4 robot arm, Neumann MT48 audio, ESP32 synth, portfolio projects). Real: Sp415, Erfan393, hevitq, Sfiso0808, upulsenarath, jgc303 (initials-only skip), ochui, Sureshpatil4348 (noreply). |
| forex (fresh) | fresh | FAILED — rate limit. |
| gold / scalper | gap | FAILED — rate limit. |

## Inserted (12, IDs 267301592–267301603) — 0 email dupes

| ID | Name | Email | Repo |
|----|------|-------|------|
| 267301592 | Ravatraj Chauhan | chauhanravatraj@gmail.com | rvchauhan99/mt5-web + mt5-api |
| 267301593 | Juan Jimenez | juanjimenez@jimeneztacleabogados.com | juanjimenez-cmd/AutoTrader-MT5 (work email — law firm, flag) |
| 267301594 | Wildan Ibn Thaha | wibnthaha@gmail.com | wildanibnthahaa/Ghaits-Ai |
| 267301595 | Brian Rotich | brianrotich909@gmail.com | YOBRA-coder/forex-app + forex-api |
| 267301596 | Srinidhi Joshi | snjoshi3917@gmail.com | Shrinidhi39/forex |
| 267301597 | Joshua Mmbando | joshua050mmbando@gmail.com | joshuammbando636-ai/Forex |
| 267301598 | Erfan Poya | poya.393@gmail.com | Erfan393/PinBarPro_XAU |
| 267301599 | Viet Hoang | hevtiq@gmail.com | hevitq/breakeven |
| 267301600 | Sfiso Ndzobo | ww.sfiso.ndzobo@gmail.com | Sfiso0808/BlackMashFX-Platform |
| 267301601 | Upul Senarath | upulsenarath49115@gmail.com | upulsenarath/lkforexea |
| 267301602 | Michal Rutka | michal.rutka@gmail.com | ochui/meta-trader-zeromq (contributor) |
| 267301603 | Jaromir Muller | jaromir.muller@gmail.com | ochui/meta-trader-zeromq (contributor) |

## Dupes (2, email-based)
- Matteo Antoci (matteo.antoci@gmail.com) — contributor to JesusRS1/stock-trade-finance-api, already in DB.
- Elder Muia (eldermuia3@gmail.com) — eldermula/forex, already inserted by a sibling earlier today.

## Dry holes / skip-on-sight (new this tier)
- `clainenxx/MT5-Logger` (Geordd, noreply), `Mifimn/mt5-trading-charts` (Musa Ayoola Shittu, noreply —
  real name but no personal email), `vasoyaprince14/ai-trade` (`ai-trade@local`), `dothaihung92/FOREX`
  (noreply@anthropic.com — AI-gen), `Prathmesh3105`/`sateeshmachineni`/`Orucho254`/`Phindulo60`/
  `Sureshpatil4348`/`atalaymurat` (noreply-only).
- `jgc303/MT4_Algo_FULLindicators` — email `juliangabrielc303` → "Julian Gabriel C." (surname is
  initial only, handle `jgc303` confirms J.G.C.) — no full surname, skip.
- `Csueldo76/Forex` — `csueldo1976` → "C. Sueldo" (initial only, no first name), skip.
- `yuriongit/forex-trading-bot` — git "Yuri O." (surname = initial only), skip.
- `nyambik3-ux/forex` — handle = email local-part "nyambik3" (no real name), skip.
- `Selorm101/Forex` — handle "Selorm" vs email "jaysonstones23" = MISMATCH, skip.
- `yaxir657/Yasir657_xauusd` — handle "Yasir" vs email "siamasif1230" = MISMATCH, skip.
- `lordluca-fr/forex` — git "djaka" + email "sgdjaka" (handle/email/name all mismatch), skip.
- `andranovia/py-backtest-mt5-sma20` — three conflicting identifiers (git "Myre" / handle "andranovia"
  / email "yeromrenandra07"), association unreliable, skip.

## Name inference patterns (new)
- **Patronymic "Ibn Thaha":** `wildanibnthahaa` + `wibnthaha@` → "Wildan Ibn Thaha" (Indonesian/Arabic
  "ibn" = son of; keep "Ibn Thaha" together as surname component).
- **Handle-first + email-surname + shared digit marker:** `Erfan393` + `poya.393@` → "Erfan Poya"
  (the repeated "393" in BOTH handle and email confirms same person — handle gives first, email gives last).
- **Brand-handle + personal email:** `YOBRA-coder` (brand-ish) + `brianrotich909@` → "Brian Rotich"
  (Kenyan; email local-part authoritative).
- **Surname-first email local-part:** `chauhanravatraj@` → "Ravatraj Chauhan" (Indian; "chauhan" =
  surname placed first in local-part).
- **Surname-first handle + email gives full name:** `sfiso0808` + `ww.sfiso.ndzobo@` → "Sfiso Ndzobo"
  (South African; "ww." prefix is noise, "sfiso.ndzobo" is authoritative).

## Next-run guidance
- The Jul 2–10 historical gap is now **partially** mined (forex + mt4 terms done via order=asc). The
  `gold`, `scalper`, `mql5`, `exness`, `metatrader`, `xau`, `smc`, `candlestick`, `trading-bot`,
  `tradingview` terms on the SAME `created:>2026-07-01 + order=asc` window are still untapped for the
  Jul 2–10 slice. **Use `sort=created&order=asc` to isolate old repos — `order=desc` re-surfaces the
  already-mined recent repos.**
- Fresh today window (`created:>2026-08-24`) is heavily mined by concurrent siblings — expect high
  email-dup rate; the canonical terms (forex/mt5/xauusd) yielded mostly Tier 80 dups already.
- **Rate-limit discipline:** front-load highest-value searches, then switch to clone-only. `git clone`
  is unthrottled and the real yield is in commit emails, not search breadth.
- Confirmed still-DEAD: fresh-term compounds (mt5-python/telegram-mt5/fx-strategy/fx-quant/etc.) per
  Tier 80. Do NOT compound terms.
