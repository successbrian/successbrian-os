# Tier 71 — Aug 24, 2026 cron #3 (third run same day)

7 prospects inserted (IDs 263236538–263236544). Third same-day run after Tier 69 (26) and Tier 70 (10).

## Method

- Tier 69 swept 22 canonical terms `created:>2026-08-22`; Tier 70 swept 16 more fresh terms on the same
  2-day window. Most bare terms were already mined for this window.
- **🔑 Third-run protocol:** canonical terms re-run with the NARROWER `created:>2026-08-23` (today-only)
  window surfaced NEW repos created after Tier 69/70's sweeps. Productive today-only terms: `forex` (26),
  `mt5` (13), `xauusd` (5), `xau` (12), `gold` (131), `metatrader` (6), `scalper` (7), `forex-trading` (3).
- Fresh terms `bollinger`/`macd`/`rsi`/`supertrend`/`fibonacci`/`hedging`/`breakout` = near-100% noise
  (stock/options/crypto/homework), confirming the rotation-map verdicts. `mql5`/`forex-bot`/`expert-advisor`
  today-only = 0-2 (already dry).

## Inserted (name | email | repo | how name found)

| Name | Email | Repo | Name source |
|------|-------|------|-------------|
| Pushkar Jain | pushkar.jain.230601@gmail.com | VectorX01/Local-Stochastic-Vol-Pricer-Delta-Vega-Hedging-Simulator-FX-Equity-Vol | git name + profile name |
| Halit Dogan | halitcandogan@gmail.com | halitcanbaba/biquote-sdk (forex market-data API, MT5) | profile name |
| Hardik Chapla | chaplahardik009@gmail.com | hardikchapla/SwingForex_NodeJS (repo empty; email from importExport) | profile name |
| Lorae Safedien | loraesafedien@gmail.com | 05Lorae/xauusd_pwa (XAUUSD screenshot analyzer PWA) | email local-part |
| Thierry Savadogo | savadogothierry6@gmail.com | savadogothierry6-del/thierryano-gold-bot | email local-part (surname-first) |
| Le Duy Toan | leduytoanupes@gmail.com | leduytoanupes-prog/gold-bot | email local-part (Vietnamese) |
| Onyema Ebuka | onyemaebuka3@gmail.com | ivannt-ux/FTX (Forex Traders X) | email local-part (Igbo) |

## Key patterns (durable)

- **Handle-only git names + personal emails ARE still insertable when the email local-part is name-bearing**
  (savadogothierry6→Thierry Savadogo, leduytoanupes→Le Duy Toan, onyemaebuka3→Onyema Ebuka, loraesafedien→
  Lorae Safedien). The email is authoritative for the name. This is distinct from the "name/email MISMATCH"
  skip (where email maps to a DIFFERENT name than the handle).
- **Profile-name cross-ref:** `halitcanbaba` profile name = "halit dogan"; `VectorX01` profile name = "Pushkar
  Jain"; `hardikchapla` = "Hardik Chapla". Always hit the Users API for cloned repos — many have profile names
  even when git config is handle-only.
- **Third-run reality check:** net-new drops hard (7 vs 26/10) because the full 2-day window is already mined.
  The name/email BOTH-present pool is the real constraint — most repo authors are handle-only + noreply, or
  named + no public email.

## Dry holes / skips this cycle

- `qileqile97` (4 serious MT5 C++ repos: MT5Manager_MinimalAPI, MT5Gateway.Initiator/Acceptor.QuickFix,
  mt5_dashboard_auto_program) — personal email `qile97@gmail.com` but NO name anywhere, all handle-only. Skip.
- `fabio1l208-prog/catalogador-pro-web` — package.json author = "Catalogador Team" (brand), personal commit
  email but no individual name. Skip.
- `teamdioski-beep` (modular MT5 trading bot) — `teamdioski@gmail.com`, no name. Skip.
- `VectorX01` Pushkar Jain — CONFIRMED name, but note his repos are rates/options/vol quant (FX-Equity vol
  pricer is the forex-adjacent one). Kept as quant/fx developer.
- `abdureyu987-cmd` (Global-Forex-Risk-Calculator) — personal email but no surname, README bare. Skip.
- `Hewkaw02/Gold-Sight-by-OI` — `phitchya.cha@mahidol.ac.th` (Thai academic email, name "Phitchya Cha" but
  .ac.th not personal). Skip.
- `kjaydeep842/goldrate` — "Jaydeep Vika" but repo is a gold-price ticker webapp (commodity, not trading). Skip.
- `dGreytAzter/xauaifundamentals` — real name "Joven Ison" (PH) but noreply-only. Skip.
- `nadirais84-droid` — "Надир Айсямуллаев" (Nadir) but `.local` Mac email. Skip.
- `carlosrayodiaz-byte/goldxauusd` — Claude noreply commits only. Skip.
- `minkingkong`/`dannyxoxz` — name/email MISMATCH (handle vs email local-part map to different names). Skip.
- `d69barrion-web` (Daniel Barrion) — already inserted by Tier 69.
- `lkjhnothing-wq` (XAUUSD-Liquidity-Sweep-Signals) — `lkjhnothing@gmail.com`, no name. Skip.
- `a912140-lang`/`jakkapongza6707-bot`/`leduytoanupes`(dup) — see insert list; jakkapongza surname unparseable.
