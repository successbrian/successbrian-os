# Forex Scout — Tier 82 (Aug 25, 2026 cron #5, ~19:20 UTC)

Fifth run Aug 25 (~2h after Tier 81 at 17:25). **Result: 32 net-new prospects (IDs
267303118–267303149), 0 email dupes.** Total forex-scout people now ~830.

## Strategy — clean RANGE query for the Jul 2–10 gap

Tier 81 flagged the Jul 2–10 historical gap as untapped for gold/scalper/mql5/exness/
metatrader/xau/smc/candlestick/trading-bot/tradingview. Instead of the `created:>2026-07-01
+ order=asc` hack (which returns ALL repos Jul 2→now and forces you to eyeball the old slice),
used the **explicit range `created:2026-07-02..2026-07-10`** — cleanly isolates the gap, no
`order=asc` needed. 10 terms × 40 results = 347 filtered candidates, cloned 60, 50 repos had
personal emails, 32 clean prospects (~53% of cloned repos yielded an insertable person).

## Terms and outcome

| Term | Candidates | Yield |
|------|-----------|-------|
| mql5 | ~38 | HIGHEST — real EA/indicator devs, personal emails |
| metatrader | ~30 | high — MT5 EA authors |
| scalper | ~28 | high — gold/XAU scalper EAs |
| smc | ~27 | medium — ICT/SMC devs (filter homework/denoising/cisternas) |
| xau | ~20 | medium — XAUUSD bots (filter `xauwqu`/`xaunls`/`xauchb` random-5char spam farms) |
| gold | ~8 real | low — jewelry/theme noise dominates |
| candlestick | ~5 real | low — mostly stock/crypto charting libs |
| trading-bot | ~5 real | low — mostly crypto/stock |
| tradingview | ~5 real | low — mostly MCP/charting |
| exness | 0 | dead (matches "ex-*" substring, e.g. "ex machina") |

## Inserted (32) — sample name patterns

- **Japanese:** Tomoki Tajima (tomokitajima@ — handle `kanta615` mismatch, email authoritative)
- **Turkish:** Furkan Abbasioğlu (furkan_abbasi233@outlook — ğ kept; other email was noreply.mql5.com, skip)
- **Iranian:** Hamid Salari, Ehsan Rasooli (ehsanrasooli007 — pseudonym handle `Areuoko`, email authoritative), Ibrahim Almoghrabi
- **South African surname-first email:** Elisha Muwanguzi (muwanguzielisha28 → "Elisha Muwanguzi"), Aphelele Gwala (gwalaaphelele73 → "Aphelele Gwala"), Abram Mojalefa, Tshepiso Lebogo (tshepijlebogo07 → "Tshepiso Lebogo")
- **Portuguese:** Francisco Pinheiro (fpinheiro921 + francisco@quanttrading.com), Marcelo Ribeiro (mar30ribeirooliveira → "Marcelo Ribeiro Oliveira", kept "Ribeiro")
- **Indonesian:** Ahmad Hidayat (ahmadnurhidayat271), Rizqi Putra, Peter Hartawan, Sugrid Promsen
- **Nigerian:** Timilehin Shobande (git "Shobande Timilehin" + email timilehinayobami → "Timilehin Shobande")
- **Bulgarian:** Stefan Georgiev (tefcho.geo@ — git name authoritative)
- **Work-email flag:** Chiheb Sakly (chiheb.sakly@oddo-bhf.com — Oddo BHF bank, keep+flag)

## Skips (new this tier — no clean first+last)

- Handle=email single-word: xiricha, marthandan, chicaldc, machaniconico, guedesyy (xsatcar)
- First-name-only: nawfdev (Nawfal), jin5bps (Jin), SatangThevalue (Thanaphol), Yamsim-bot (Jesco),
  vrachmd (Vieri + "ag" initials), chatuponforex-afk (K. Chatupon — Thai, no surname), hakimibob
  ("Hakimi Bob" reversed ambiguous)
- Name/email mismatch: ardani17 (ardani vs adifta22), GUSLABA (Gus Laba vs agoeskonter),
  damatspb-cmd (hayamgeprex vs damatspb), irana2514Rooz (rooozshooo)
- Brand/bot emails only: MotionMind007 (hermes@motionmind.store + njanuardy8 initial-only)

## Next-run guidance

- The Jul 2–10 gap is now **fully mined** across all 10 terms. Next untapped slice: **Jul 11–31**
  via `created:2026-07-11..2026-07-31`. Same terms should yield a fresh batch (mql5/metatrader/
  scalper/smc/xau are the workhorses).
- Fresh today window still mined by siblings — do NOT re-run `created:>2026-08-24` canonical.
- `exness` bare term confirmed dead on the gap (ex-* substring collisions). `trading-bot`/
  `candlestick`/`tradingview` mostly crypto/stock on this window — deprioritize vs mql5/metatrader.
