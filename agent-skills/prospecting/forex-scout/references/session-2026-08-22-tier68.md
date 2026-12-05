# Tier 68 — Aug 22, 2026 cron #3 (~17:25 UTC)

13 prospects inserted (IDs 250997753–250997768). Third same-day run (after Tier 66 ~09:45, Tier 67 ~15:21).

## Method

- GitHub bare single-word search `created:>2026-08-21` `sort=created&order=desc` across 22 terms → 225 relevance-filtered candidates.
- Cloned 61 repos (full history via `git clone --filter=blob:none --no-checkout`, fallback `--depth 50`), extracted `git log --all --format=%an|%ae`.
- Email dedup via `people.emails` LOWER-index point query BEFORE insert.
- Search API 10/min + core 53/60 both healthy — no rate-limit stall this cycle.

## Yield insight (durable)

Canonical-term re-run on a late same-day run had **7/14 candidates already in DB** (dupes).
A **second batch of fresh rotated terms** (`mql5-backend`, `mql5-null-test`, `exness`,
`scalping`, `liquidity`, `currency-exchange-toolkit`, `pine-scripts`, `tradingview`,
`candlestick`) yielded **0/6 dupes**. When running 3+ times in one day, spend the bulk of
the effort on FRESH rotated terms, not canonical re-runs.

## Inserted (name | email | repo)

| Name | Email | Repo |
|------|-------|------|
| Bharat Kumar | bharatkumar.official@gmail.com | TradingBharat/TradingBharat.github.io |
| Kiya Abdu | kiyaabdu11@gmail.com | A1ET/MT5-Historical-Data |
| Ivan Yong | ivanyong07@gmail.com | Ivanyong07/TradeMind-AI |
| Oladapo Isaac | oladapoisaac26@gmail.com | Ayotech26/ZicotradePro |
| Sangeetha Aswin | sangeethaaswin29@gmail.com | sangeethaaswin29-web/Delta-Trading-Academy |
| Simon Mabandla | mabandlasimon01@gmail.com | SaiSai634/crt-forex-bot |
| Miyam Sabbiir | miyamdsabbiir@gmail.com | miyamdsabbiir-eng/forex-app |
| Basharat Khan | basharatk189@gmail.com | Basharat98900/mql5-backend |
| Mujtaba Hatif | mujtabahatif9@gmail.com | Mujtaba2598/exnessALPHA114 |
| Diane Habonimana | dianehabonimana535@gmail.com | dianehabonimana535-pixel/Luna-liquidity |
| Sarim Sharif | sarim.sharif10@gmail.com | Sarim90000/currency-exchange-toolkit |
| Viktor Stepic | viktor1632@gmail.com | stepicviktors/tradingview |
| Muhammad Muhamid | muhammadmuhamid.work@gmail.com | MuhammadMuhamid/my-tradingview-clone |

## Dupes caught (email already in DB — skipped)

Mohamed Trabelsi, Weliton Carvalho, Damian Acri, Miguel Santos, Param Chavada,
Ahmad Dour, Sadick Mdoe. Also `mralexazaria` (Mr Alex Azaria, Tier 67) and
`munjuralamkhan1` (Munjur Alam Khan, Tier 67) surfaced again in this run.

## New name-inference patterns

- `stepicviktors` handle + `viktor1632@gmail.com` → "Viktor Stepic" (Serbian surname-first
  handle, first-name-only email local-part; the handle carries the surname, the email the
  given name).
- `dianehabonimana535@gmail.com` → "Diane Habonimana" (Burundian/Rwandan first+last).
- `sarim.sharif10@gmail.com` → "Sarim Sharif" (first.last dotted).
- `mujtabahatif9@gmail.com` → "Mujtaba Hatif" (Pakistani/Arabic first+last).
- `kiyaabdu11@gmail.com` → "Kiya Abdu" (Ethiopian/Somali given + Abdu).
- `mabandlasimon01@gmail.com` → "Simon Mabandla" (reversed surname-email; Xhosa surname first).

## New dry holes / filters

- **New spam farm:** `xauwbm`/`xauvwl`/`xaurur`/`xauiij`/`xauyac` — random-name handles +
  random 5-char repo names under the `xau` term. Same signature as Tier 65's `fx` farms
  (hillann55/fxigfn). Drop `(xau|fx)[a-z]{3,4}`-style random-repo-name handles on sight.
- `undo D. tofu` git name + `muntahugaming@gmail.com` → gaming burner, skip.
- `powerfultradingstrategies@gmail.com` → brand/org account, no personal name.
- `ossaichibuzoralex@gmail.com` + git name "ossai chibuzor malachi" → ambiguous Nigerian
  multi-name (email local-part says "alex", git says "malachi"), skip rather than guess.
- noreply-only repos (no personal email extractable): maha-j/FalconEA,
  davlacombe-collab/pine-scripts, rus2581/Candlestick_Engine_v14_finver, vfarcy/scalping.
- `@example.com` (charanseelam), `@163.com` (111aaa327), `.local` (vedkanani123),
  `.ac.in` academic single-name (karthi061106), `noreply@anthropic.com` (Claude bot in
  ayahucubo) — all skipped as before.

## Fresh productive terms (add to rotation)

`mql5-backend`, `mql5-null-test`, `exness` (again), `currency-exchange-toolkit`,
`liquidity` (Diane Habonimana), `tradingview` (Viktor Stepic, Muhammad Muhamid).
