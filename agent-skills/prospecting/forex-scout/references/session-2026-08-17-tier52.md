# Forex Scout — Tier 52 (Aug 17, 2026 cron #3)

## Result: 7 prospects (IDs 237842938–237842944)

| Repo | Prospect | Email |
|------|----------|-------|
| JasonPieterK/MT5Bot | Jason Pieter K | jasonpieterk@gmail.com |
| MathiasBorgers/crypto-scalper | Mathias Borgers | r1042591@student.thomasmore.be |
| aarnav1729/forexfirst | Aarnav Singh | aarnavsingh836@gmail.com |
| Fsociety-T/portfolio | Taoufik Khajrou | taoufikkhajrou2001@gmail.com |
| Quadripr0/tradeintrotec | Salahudeen Quadri | salahudeenquadri89@gmail.com |
| TeemaHover/GOLD_TRADING | Temuulen Hover | temuulenhover@gmail.com |
| shunchakibalki-bot/telegram-signal-bot | Shunchaki Balki | shunchakibalki@gmail.com |

Also linked a 2nd email for existing Genesis Diaz (id 237512960): geneferdiaz@acd.edu.ph (alt academic domain).

## Productive bare terms (created:>2026-08-16)
`scalping` / `xau` / `gold-bot` / `mql5` / `smc` / `xauusd` / `gold-trading` / `prop-firm`

## DEAD terms this cycle (0 results)
`forex-algo` / `forex-scalping` / `mt4` / `forex-arbitrage`

## 🔑 SPAM-FARM FINGERPRINT (new, high-value filter)
The `xau*`, `smc*`, and `ict*` searches are heavily polluted by auto-generated repos named:
`{handle}/{xau|smc|ict}{3-random-lowercase-letters}`

Examples seen Aug 17:
- `mrnierson/xaucsw`, `phibig25/xaubmz`, `alekshuselperene/xauhbw`, `olemenfi/xauact`, `similtimalees/xauyot`, `alexilu9/xauxaq`, `jamy-mebra/xaulbg`, `demanuga/xauswt`, `rantina-ofsermen/xaubns`, `javierdew/xaulxa`, `yullashai/xaulei`, `uedhawb/xauspm`, `mikhanbusfe/xauytk`, `zedhaarrane/xaurmt`
- `arcialbraties/smcaou`, `rantina-ofsermen/smcihi`, `zedhaarrane/smcngo`, `jakpersheffix/smcbmm`, `simaniackatue/smchct`, `alecciu/smciiw`, `meboe003for42/smcdqs`, `ikamjamer7599/smcuog`
- `mrnierson/ictgyp`, `tralodjamra/ictujk`, `tlybbl/ictkmd`, `monsonshaesel/ictens`, `mwongonhkou/ictrcp`, `theromikdev/ictkkz`, `vughezzhaka/ictfvf`, `vaotasav/ictgoz`, `popoy35/ictst`

**Rule:** skip ANY repo whose name matches `^(xau|smc|ict)[a-z]{3}$` OR has an empty description combined with a random-letter-suffix handle. These are template/spam farms with no commit emails.

Also still active: `fiemoulawvet-commits` farm ("It is an forex bot" ×3 repos — Lawvet-fx-puls, Trading-robot-plus-, Bot).

## Overlap with earlier cron runs
5 of 8 first-batch candidates were ALREADY in DB from cron #2 (IDs 237798519–237798521, 237732952–237732954):
- Aaryan Chawrey (aaryanchawrey0@gmail.com)
- Tolbert Okoth (osumba30@gmail.com)
- Genesis Diaz (genesis.diaz@jmc.edu.ph)
- Mohammed Ryiadh (m.readh03@gmail.com)
- John-Max Rose (juniormaxx1285@gmail.com)

**Always run `SELECT count(*) FROM people.emails WHERE lower(email)=lower('<email>')` before inserting** — same-day overlaps are common when two crons fire within hours.

## Dry holes (masked emails)
- `arturo07h/forcasting_mt5_xauusd` — Arturo Hernandez Lopez (Mexico City, "Data Analyst | Economits") but ONLY `users.noreply.github.com` commits. No personal email in repo/README. SKIP.
- `soumya-pratik/xauusd-future-contract-calculator` — Soumya Pratik Senapaty, ONLY noreply commits, no personal email. SKIP.
- `Luffytheone04-hub/MT5-EA-FRONTEND` — "david" (oluwagbemiga183@gmail.com) single name, no surname. SKIP.
- `Maryam2013-bit/GoldAIPro` — mn.rad2013@gmail.com unparseable to surname. SKIP.
- `ShrfMiya/miyafxtech` — miyarolli@gmail.com, no real name. SKIP.
- `vudo805/XAUUSD_M1` — "ndo@rptu.de" (German uni), handle mismatch. SKIP.
- `Linzh001/tradingbot` — QQ email, handle name only. SKIP.
- `decobage-dev/MQL5` — vandre messias, `procergs.rs.gov.br` gov work email. SKIP.
- `HunterElitebot/Gold-Signal-Bot` — ufkyldz2227@gmail.com unparseable. SKIP.
- `Skgrow20/gold-21-50-ema-bot` — skgrowth1320@gmail.com unparseable. SKIP.

## Name-inference wins this cycle
- `jasonpieterk@gmail.com` → "Jason" "Pieter K" (handle+email both say it)
- `taoufikkhajrou2001@gmail.com` → "Taoufik" "Khajrou" (Moroccan; handle Fsociety-T)
- `salahudeenquadri89@gmail.com` → "Salahudeen" "Quadri" (Nigerian Muslim)
- `temuulenhover@gmail.com` → "Temuulen" "Hover" (Mongolian)
- `shunchakibalki@gmail.com` → "Shunchaki" "Balki" (handle split)
- `aarnavsingh836@gmail.com` + profile "aarnav singh" → "Aarnav" "Singh" (Minneapolis founder)
