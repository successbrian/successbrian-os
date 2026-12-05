# Cycle 56 — zcash/orchard + sapling-crypto discovery, librustzcash/scorex/halo2 leftovers (10 leads)

Date: Aug 17, 2026 (crypto-scout cron)
DB: 871 → 881 (10 net-new)

## Strategy

Executed cycle55's next-cycle plan:
1. Opened 2 NEW zcash-family repos: `zcash/orchard` + `zcash/sapling-crypto` (small pools, mostly ECC core already in DB).
2. Finished `zcash/librustzcash` (depth 200), `ScorexFoundation/Scorex` (depth 100), `zcash/halo2` (depth 100) leftover pools.
5 repos → ~180 raw author lines → 24 fresh candidates after email dedup → inserted top 10.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Deirdre | Connolly | durumcrustulum@gmail.com | zcash/orchard+halo2 | crypto,zcash,developer | 237511415 |
| Kris | Nuttycombe | kris.nuttycombe@gmail.com | zcash/orchard+halo2 | crypto,zcash,developer | 237511416 |
| George | Tankersley | george.tankersley@gmail.com | zcash/sapling-crypto | crypto,zcash,developer | 237511417 |
| Hazel | OHearn | gygaxis@protonmail.com | zcash/orchard | crypto,zcash,developer | 237511418 |
| Onyeka | Obi | onyeka.obi@gmail.com | zcash/orchard+librustzcash | crypto,zcash,developer | 237511419 |
| Terrell | Russell | terrellrussell@gmail.com | zcash/halo2 | crypto,zcash,developer | 237511420 |
| Sergey | Tolmachev | tolsi.ru@gmail.com | ScorexFoundation/Scorex | crypto,ergo,developer | 237511421 |
| Dmytro | Kaidalov | dmtr.kd@gmail.com | ScorexFoundation/Scorex | crypto,ergo,developer | 237511422 |
| Dario | Capecchi | dario.capecchi.m@gmail.com | zcash/librustzcash | crypto,zcash,developer | 237511424 |
| Schell | Scivally | efsubenovex@gmail.com | zcash/librustzcash | crypto,zcash,developer | 237511425 |

Notables: Deirdre Connolly = **Zcash Foundation ZK engineer** (ex-ECC, durumcrustulum); Kris Nuttycombe + George Tankersley = **Electric Coin Co core**; Sergey Tolmachev = **Ergo core dev ("tolsi")**; Hazel OHearn = ProtonMail signal.

## Reservoir Status (remaining fresh candidates, ~14 named)

| Repo | Remaining |
|------|-----------|
| zcash/librustzcash | Andrew Arnott (andrewarnott@live.com), Eric Tu (tu.eric@hotmail.com), Emerson Hall (e@emersonhall.com), Gustavo Valverde (g.valverde02@gmail.com), Julian Abraham (julian.abraham@xaviers.edu.in), Michal Fousek (chlup@chlup.info), Varun Doshi (doshivarun202@gmail.com), Zoltan Fulop (zoltan.fulop.sk@gmail.com), Lorenzo Ruiz Diaz (lorenzoruizdiaz2003@gmail.com), Bradley Cushing (bradleycushing@gmail.com) |
| ScorexFoundation/Scorex | James Aman (jim.a.aman@gmail.com), Mike Aksarin (mike.aksarin@gmail.com), Victor Mikheev (victor.mikheev@gmail.com), Denis Efremov (efremov.a.denis@gmail.com) |

zcash/orchard + zcash/sapling-crypto = fully drained (entire pool = ECC core, all now in DB). halo2 drained.

## Dedup catches (already in DB)

Francisco Gindre (francisco.gindre@gmail.com) — already in DB. John Boyd, Alexander Slesarenko, Ilya Oskin, Konstantin Knizhnik (from cycle55).

## Next-cycle repos

- **Finish librustzcash/scorex leftovers** (~14 named candidates still fresh — one more cycle).
- **`monero-ecosystem/*` org** — still untouched (cycle55 flagged, not yet attempted). Try `monero-ecosystem/monero-java`, `monero-ecosystem/monero-python`, etc.
- **`ErgoProtocol/*` org** — cycle55's `ergoplatform` API returned empty; retry with `ErgoProtocol` org name (Sergey Tolmachev / tolsi repos likely live there).
- **Ergo ecosystem apps** — apply the "mine the apps not the protocol" pattern: `ergoplatform/ergo-appkit`, `ergoplatform/sigmastate-interpreter`, `ergo-pad/*`, `Spectrum-ergo/*`.
