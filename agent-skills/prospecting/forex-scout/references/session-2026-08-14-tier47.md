# Forex Scout — Session Aug 14, 2026 (Tier 47, cron ~13:43 UTC)

**Method:** BARE single-word GitHub search `created:>2026-08-13` (today). Re-ran proven terms (`xauusd`, `gold-bot`, `trading-bot`, `metatrader`, `forex`) + FRESH untried bare terms (`currency`, `xau`, `mt5-ea`, `ict`, `orderflow`, `price-action`). STRONG relevance filter + DROP filter (currency-converter/tech-ICT/e-commerce-orderflow). Cloned ~27 repos.

**Prospects found: 6 valid** (DB IDs 236993041–236993046). All from repos created AFTER Tier 46's 11:37 UTC run — the fresh window.

| Repo | Prospect | Email | Tag | Notes |
|------|----------|-------|-----|-------|
| `Awajid503/Crypto-forex-signals` | Syed Wajid | syedwajid_9@hotmail.com | forex | email-prefix "syedwajid" |
| `murderface-cpu/Deriv-Trading-Bot` | Bruce Kiptoo | brckiptoo@gmail.com | forex | profile name "Bruce Kiptoo"; "brc"=Bruce |
| `alessandroarzuffispacetraders/spacequant-sito` | Alessandro Arzuffi | alessandroarzuffi.business@gmail.com | forex | MetaTrader 5 research platform |
| `moakun/Gold` | Moatassim Barakat | moatassimbarakat@gmail.com | forex | gold trading bot; profile "Barakat Moatassim" (surname-first) |
| `fogo-spec/hfm-and-forex-tanzania` | Mathias Chidodo | mathiaschidodo@gmail.com | forex | HFM broker + forex Tanzania |
| `JosiahAshton/crypto-bot` | Josiah Ashton | josiah.ashton0@gmail.com | crypto | crypto perp (adjacent), tagged crypto |

## Key Findings (Tier 47 — NEW)

1. **🔑 FRESH BARE TERMS UNLOCKED UNCATALOGED REPOS.** Prior tiers only ran `currency`/`ict`/`orderflow` as COMPOUND terms (or not at all). Bare `currency` (30 results), `ict` (30), `orderflow` (4), `price-action` (7), `xau` (13) surfaced repos never seen: `moakun/Gold`, `fogo-spec/hfm-and-forex-tanzania`, `ady7ady7/xauusd_session_analysis_ml`, `ThomasChaw/xauusd-propfirm-strategy`, `masadaark/trade-setup`, `Craig-Pang/QuantXAU`, `vneee123/XAUUSD_DATA_ENGINE`, `bankacem/Ai-agent-forex`, `axmyz38/sous-price-action`, `RayRawat/xauusd-desk`, `kylin370-gif/vegas-channel-monitor`, `surendra2304/python-trading-bot`, `liyueheng340-sudo/leeer`, `hungnt46/xauusd_exness_tick_to_m1_starter`. 2 of 6 prospects came from these fresh terms.

2. **🔑 `currency`/`ict`/`orderflow` bare terms = HIGH false-positive rate.** Must pair with STRONG forex regex + DROP filter:
   - `currency` → currency converters/counters (Currency_Counter, Currency-Converter, Currency-converter)
   - `ict` → Information & Communication Technology repos (ICTSuraweera = person's name, but mostly tech)
   - `orderflow` → e-commerce order management (confirmed via README: `suh-a/OrderFlow` = "API REST para gerenciamento de pedidos", `ramanpandit/orderflow-frontend` = React+Vite e-commerce template). VERIFY orderflow repos via README before counting as trading.

3. **Name inference patterns (Tier 47):**
   - `syedwajid_9@hotmail.com` → "Syed" "Wajid" (South Asian title+given)
   - `brckiptoo@gmail.com` + profile "Bruce Kiptoo" → "Bruce" "Kiptoo" ("brc" = Bruce abbrev)
   - `moatassimbarakat@gmail.com` + profile "Barakat Moatassim" → "Moatassim" "Barakat" (Arabic given+family; profile wrote surname-first, email is authoritative order)
   - `mathiaschidodo@gmail.com` → "Mathias" "Chidodo" (Tanzanian first+last)

4. **DB insert pitfall (NEW):** `RETURNING id` via `psql -t -A -c` returns `"<id>\nINSERT 0 1"` — the command tag is NOT suppressed by `-t`. `.isdigit()` check on the full output FAILS. Strip to first line before `.isdigit()`, or use a follow-up `SELECT id ... ORDER BY id DESC LIMIT 1`. The person row inserts fine; only the email follow-up gets skipped if you rely on the raw RETURNING output.

## Dry holes (Tier 47, skip on sight)

- `icotech2019/Thinkwealth-Smart-Signal-Pro-EA-V2` — Solomon Ikechukwu (real name, forex enthusiast) but ONLY `@users.noreply.github.com`, no reachable email
- `ady7ady7/xauusd_session_analysis_ml` — `adrianoovv2@gmail.com` surname "ovv" unparseable
- `masadaark/trade-setup` — noreply only
- `Craig-Pang/QuantXAU` — noreply only (handle profile)
- `vneee123/XAUUSD_DATA_ENGINE` — `dafinsukses5` → "Dafin" + "sukses"(=success, not a surname)
- `bankacem/Ai-agent-forex` — Claude Assistant `assistant@example.com` (AI-generated)
- `axmyz38/sous-price-action` — `you@example.com` placeholder
- `Twispra/al-brooks-price-action-summaries` — noreply only
- `hungnt46/xauusd_exness_tick_to_m1_starter` — `.local` Mac email
- `liyueheng340-sudo/leeer` — Codex `codex@local`
- `RayRawat/xauusd-desk` — `meekaer@gmail.com` MISMATCH vs handle "RayRawat"
- `kylin370-gif/vegas-channel-monitor` — phone-number 163.com, no name
- `surendra2304/python-trading-bot` — single name "Surendra" only
- `suh-a/OrderFlow`, `ramanpandit/orderflow-frontend` — e-commerce, NOT trading
- `YukaYuu/global-markets-desk` — CS student, academic .ac.jp email, single name "Yu"
- `mofammeremphaki5-dotcom/Xauusd-`, `Lanoualbert1/forex-signaux`, `DrPotter2022/claude-currency`, `forexcheatcode/*`, `nisalsasmitha2878/ICTSuraweera` — empty clones

## Next-Cycle Rotation

Keep rotating BARE single-word terms on `created:>YESTERDAY`. Confirmed productive NEW terms this cycle: `currency`, `xau`, `orderflow` (with README verification), `price-action`. Still-untried bare candidates: `gold`, `signal`, `ea`, `indicator`, `scalper`, `propfirm`, `broker`, `forex-news`, `forex-analysis`, `fx-market`, `currency-pair`, `gold-signal`, `xauusd-bot`, `eurusd`, `gbpusd`, `usdjpy`. Apply STRONG forex regex + DROP filter (converter|counter|conversion|payment|ecommerce|order-management). Verify `orderflow`/ambiguous repos via README before counting.
