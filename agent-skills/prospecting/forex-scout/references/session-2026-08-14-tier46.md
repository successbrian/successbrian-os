# Forex Scout — Session Aug 14, 2026 (Tier 46, cron ~11:37 UTC)

**Method:** Bare single-word GitHub search (`created:>2026-08-13` today window + `created:>2026-08-10` 4-day fallback), RELEVANCE-FILTERED before clone, git-clone author extraction (NOT rate-limited), email-prefix name inference.

**Prospects found: 9 valid** (DB IDs 236947123, 236947126, 236947263–236947272)
**Total forex-scout DB: 425 (was 410)** — +9 valid, +6 garbage (marked status='garbage')

## Productive Repos

| Repo | Prospect | Email | Notes |
|------|----------|-------|-------|
| `NouranAlSharawneh/XAUUSD` | Nouran Alsharawneh | noransharawna@hotmail.com | gold forex |
| `Sacchu-1206/binance-futures-trading-bot` | Sachin Yadav | sachinyadav692003@gmail.com | crypto futures (adjacent) |
| `jd1793140-ctrl/Z-Z-QuantOS-AI-Forex-BOAT-` | Zuhair Zia | asean563@gmail.com | forex AI bot; email is handle |
| `msckell/Obsidian-Terminal` | Maximo Sckell | maximosck@gmail.com | desc: "trading journal for gold (XAUUSD)" — caught via DESCRIPTION not name |
| `tech-kick/xauusd-hourly-data` | Haider Ali | info@bluedigitalmedia.com | company info@ email (lower quality) |
| `advikmaniar/xauusd-daily-bias` | Advik Maniar | advik.maniar@gmail.com | clean |
| `Elyseues/bot-xauusd-m5` | Eliseo Rodarte | eliseo.rodarte@gmail.com | inferred from email prefix (git name="Elyseues") |
| `retro-nihilist/forexcats-to-mt5-and-custom-migrator` | Yaroslav Slavianskii | yaroslav-@tutanota.com | MALFORMED email (trailing dash) |
| `KratosvsEzio/exness-trading-bot` | Aashir Azeem | jadude19@gmail.com | Exness broker bot; email is handle |

## Garbage Marked (status='garbage', NOT counted as prospects)

| ID | Name | Why rejected |
|----|------|--------------|
| 236947118 | Claude Assistant | AI-generated repo, `assistant@example.com` placeholder |
| 236947119 | Jakeowen Ex | repo `polymarket-boilerplate` (not forex); "Ex" junk last name |
| 236947124 | Svs Sunny | "svs.sunny2517" → initials, no vowel, already flagged Tier 45 |
| 236947125 | Jerson Herrera | repo `roblox-abuse-taxonomy` — false positive from `currency-trading` term |
| 236947228 | Hung Nguyen | email `hungnguyen@Hungs-MacBook-Pro.local` — .local hostname |
| 236947229 | Ckeecx Academy | org name "CKEECX Academy", not a person |

## Key Findings (Tier 46 — NEW)

1. **RELEVANCE FILTER IS MANDATORY.** Broad single-word terms (`trading-bot`, `currency-trading`, `xauusd`) surface non-forex repos: `roblox-abuse-taxonomy`, `polymarket-boilerplate`, `Obsidian-Terminal` (forex via description!), `binance-futures`. Match name+description+topics against a forex keyword regex BEFORE clone: `forex|fx|mt4|mt5|metatrader|mql|xauusd|xau|gold|currency|eurusd|gbpusd|pip|scalp|trading|trader|expert-advisor|smc|ict|smart-money|oanda|fxcm`. Without this, ~2/6 inserts were non-forex false positives.

2. **`.local`/`.lan`/`.home` Mac hostname emails are common** in fresh git repos (macOS default git email = `name@Hostname.local`). Reject domains `.local|.lan|.home|.internal|.corp|.intranet`. Example: `hungnguyen@Hungs-MacBook-Pro.local`.

3. **Org names in git author** must be rejected: `CKEECX Academy`, `...Studio`, `...Lab`, `...Capital`, `...Fx`. Add junk-last-name blacklist + full-name org regex (academy|studio|lab|team|capital|trading|fx|...).

4. **AI-generated repos** — `Claude Assistant <assistant@example.com>`, `Replit Agent <agent@replit.com>`. Reject AI tokens (assistant|claude|gpt|copilot|replit|openai|...) in git name + `example.com`/`example.org` domains.

5. **Name inference hardening:** require each part ≥3 chars (not ≥2), ≥1 vowel each, and a junk-last-name blacklist (`ex`, `io`, `com`, `dev`, `bot`, ...). "jakeowen.ex" → "Jakeowen Ex" was garbage; "svs.sunny" → no-vowel reject.

6. **DB cleanup pitfall (NEW):** `DELETE FROM people.emails` hits the `people.pipelines` FK (FOR KEY SHARE check) and `lyra_pipeline_monitor.py` actively calls `pg_terminate_backend` on connections mid-query → the DELETE gets killed and the people DELETE then fails on `emails_person_id_fkey`. **Workaround: mark garbage rows with `UPDATE people.people SET status='garbage'` instead of DELETE.** The enrichment pipeline only processes status='new'/'raw'.

7. **Yield reality:** 159 relevant candidates → 9 valid (5.7%). The 4-day window is heavily saturated (19 dup, 124 handle-only/noparse). Fresh single-word terms (`xauusd`, `metatrader`, `forex-ai`, `mql4`) still surface uncataloged repos — `xauusd` alone yielded 5 of 9 this cycle.

## Next-Cycle Rotation

Keep rotating fresh single-word terms: `xauusd`, `metatrader`, `forex-ai`, `mql4`, `forex-bot`, `fx-trading`, `gold-bot`, `exness`, `deriv`, `oanda`, `fxcm`. Always apply relevance filter + email-domain filter + org-name filter + AI-token filter + vowel-checked name inference. Use `created:>YESTERDAY` (exclusive) for the daily window; widen to `created:>DATE-4d` only with fresh untried terms.
