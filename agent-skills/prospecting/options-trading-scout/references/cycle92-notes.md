# Cycle 92 Notes — Aug 27, 2026

## Result
- **13 clean net-new** (DB people 2015 → 2030 raw, emails 1992 → 2007; 2 invalidated post-review).
- IDs 270210337–270210351.

## Method
Clone harvest (`--filter=blob:none --no-checkout`) + GitHub search, 7 angles (per cycle-91 "next"):
- `option chain api` p4 (30), `wheel strategy options` p4 (16),
  `options greeks dashboard` p3 (30), `rho vega greeks options` p2 (24),
  `vega greeks options` p1 (30), `delta gamma theta greeks` p1 (30),
  `vanna vega options` p1 (4).
- 140 unique repos → 137 cloned → 141 candidates → 95 fresh → 15 inserted → 13 clean.

## Clean net-new (13)
- Surendar Singh (surendarsingh2002@gmail.com, surnr/option-chain-algotrade)
- Vasu Patel (patelvasu1997@gmail.com, vpress000/NSE-Option-Chain)
- Revanth Galam (galamrevanth@gmail.com, revanthg04/OptionChainAPI; casing fixed from "galam")
- Meghana Sancheti (meghana.sancheti@gmail.com, meghana-0211/Options-Data-Processing-Platform)
- Hirak Jyoti Kalita (hirakjkalita71@gmail.com, hirdav/LiveStream_OptionChain-with-Websocket-Upstox-Api)
- Sarmen Sinanian (sarmen.sinanian@yahoo.com, SarmenSinanian/TDAmeritradeAPI-Data-Pipeline)
- Leandro Vallejos (leandro.izqvallejos@gmail.com + leandro.vallejos@icloud.com, leoi137/Robinhood-Live-Option-Chain-Download)
- Shyam Sawarna (shyam.sawarna@gmail.com, anurag-roy/kite-option-chain)
- Harvinder Shah (harvinder.shah@gmail.com, harry-100/Options-Wheel-Strategy)
- Roberto Veiga (roberto.veiga@ufabc.edu.br, rgaveiga/wheel_mc)
- Julien Chaffraix (julien.chaffraix@gmail.com, jchaffraix/WheelStrategy)
- Prachi Mohite (prachim392@gmail.com, prachimohite1/nifty-option-analysis-dashboard)
- Krishan Kucheria (krishankuch2007@gmail.com, krishank1212/options-greeks-dashboard)

## Invalidated (2) + fixes applied
1. **Arunkumar Itsm <arunkumar.itsm@gmail.com>** — git name was `Mak-Arun`, surname "Itsm"
   leaked from the email local-part (`arunkumar.itsm`). "Itsm" is an email token, NOT a surname.
   Invalidated (status='invalid', last_name=NULL, email validation_status='invalid').
   **NEW pitfall: dotted/camel email local-parts produce fake surnames when the git name is a
   single-token handle** — `recover_name_from_email` split "arunkumar"→"Arunkumar" + "itsm"→"Itsm"
   because the git name "Mak-Arun" contained no space so the recovery path fired on a hyphenated
   handle it couldn't split cleanly. Watch for hyphenated single-token git names + dotted local-part.
2. **Leandro Vallejos (duplicate person)** — same person committed with gmail + icloud emails;
   the drain script created two person rows. Merged: moved secondary email to primary person,
   invalidated the duplicate person row.

## Key findings / pitfalls (NEW — cycle 92)
1. **Email local-part artifacts can become surnames** via `recover_name_from_email` when the git
   name is a hyphenated single-token handle ("Mak-Arun"). The split produced "Arunkumar Itsm".
   Mitigation: treat `itsm`/token-like local-part segments as non-name; and for hyphenated git names
   don't trust the email recovery blindly.
2. **Same-person multi-email ~1-2 per cycle** (Leandro Vallejos gmail+icloud). Always post-review
   the inserted batch for first+last name collisions and merge before the enrichment loop locks
   rows into pipelines.
3. **`option chain api` p4 and `wheel strategy options` p4 still fresh** — most of the 13 clean came
   from these two deeper pages (option-chain / wheel / upstox / robinhood / tda). The greeks-dashboard
   p3 + rotated greek p1 angles contributed a handful (options-greeks-dashboard, black-scholes).

## Next cycle
- `option chain api` p5, `wheel strategy options` p5, `rho vega greeks options` p3,
  `vega greeks options` p2, `options greeks dashboard` p4.
- Rotate greeks further: `delta vega greeks`, `theta vega greeks`, `charm vanna greeks`.
- Skip: `vanna vega options` (p1 = 4, mostly dup), `covered call screener`/`cash secured put`/
  `options profit calculator` p1 (saturated), `vanna charm options` p2 (0).
