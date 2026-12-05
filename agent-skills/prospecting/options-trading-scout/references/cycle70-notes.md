# Cycle 70 (Aug 24, 2026) — Retail thetagang/wheel/csp/iron-condor p2 sweep

**Result: 20 clean net-new** (38 raw inserted → 18 invalidated on review;
DB people 1413 → 1451, emails 1389 → 1427).

8 angles (`thetagang`, `theta gang`, `covered call options`, `wheel strategy options`,
`cash secured put`, `iron condor options`, `poor man's covered call`, `options trading bot`)
× p1+p2 → **221 unique repos** → clone `--depth 100` → extract authors → filter →
dedup → insert. Cycle-69 reserves were EMPTY (68-file entries = 65 dup + 3 garbage:
Yang Ye/credmark corp, Tommaso Resta/IP-literal email, Davis Edwards famous-dup).

## 20 clean net-new (highlights)
Sankar Srinivasan, Joe Mcnaughton, Jason Chitla, Leonardo Galante, Yazan Alatrach,
Dhruv Mantha, Jake Schmidt, Samed Ozdemir, Badreddine Bidouli, Sascha Kolski,
Diogo Macapa (optionos.dev), George Lugo, Roman Eisenbarth, Rajesh Kumar,
Gopal Jamnal, John Bacic, Zifan Li, Ryan Flatley (huskers.unl.edu),
Aym Abdalla, Prasannakumar Kanderi.

## 18 invalidated on post-review (garbage that SLIPPED past script filters)
**NEW FILTERS needed in the script (add these):**

### Corp/bot email domains (add to CORP_DOMAINS)
- `hermes-agent.dev` ← Hermes-authored commit ("Hermes Bot" hermes@hermes-agent.dev)
- `galaxyoversea.com` (Galaxy crypto), `8dge.com.my` (Strike Capital),
  `sweetgreen.com` (restaurant chain!), `okg.com` (OKX/OK Group crypto),
  `servloci.in` (IT services).

### Handle/publisher surnames that look like 2-token names (add to BAD_SURNAME)
"Invest" (Traderx Invest), "Watcher" (Janus Watcher), "Bot" (Trading Bot, Hermes Bot),
"Publisher" (Sensex Publisher), "Design" (Analista Design), "Vitaly" is fine but
"Trader Vitaly" = handle. Roman-numeral surnames: "Chris II" → title-cased to "Chris Ii" — reject.

### Email domain heuristics
- `example.com` = placeholder (Matthew Karsten matthewkarsten@example.com).
- `*.attlocal.net` with `unknown<hex>` prefix = dynamic ISP reverse-DNS, not a mailbox
  (Aditya Alle asalle@unknown26a6c6189959.attlocal.net).
- Name/email mismatch on spammy binary-options bots (`quotex-bot`, `pocket-option-bot-pro`):
  "Madian Isa" ← golamh098@gmail.com (mismatch), "Trader Vitaly" ← trader.vitaly@gmail.com.

### Lesson
The `thetagang`/`theta gang`/`covered call`/`wheel strategy`/`cash secured put` retail
angles are now HEAVILY mined (cycle 69+70). Future cycles: rotate to
`poor man's covered call` p3+, `iron condor` p3+, `diagonal spread`,
`credit spread`, `naked put`, `collar strategy`, `buy-write`, `sell put`,
`option screener`, `options income`, or quant p3+ (local-vol/heston/sabr/short-rate).
Expect >50% dup rate on retail angles now.

## Next cycle recommendations
- Retail p1/p2 now saturated — rotate to spread-strategy angles (`credit spread`,
  `diagonal`, `calendar spread`, `iron butterfly`, `collar`) + `option screener`/
  `options income`/`buy write`.
- Add the new corp/bot domains + bad-surnames above to the script BEFORE running.
- Post-review every insert batch; expect ~30-45% garbage rate on raw retail sweeps.
