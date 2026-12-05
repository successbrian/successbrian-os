# Forex Scout — Aug 30, 2026 Cron Run

**Result:** 8 net-new prospects (IDs 277827394–277827503). 2 dups skipped (Brieuc Leysour, Eduardo Barata).
DB count: 778 → 786.

## Run configuration

- **Script:** `forex_scout_v3.py` (WINDOWS patched Aug 30 to add NOV-2024)
- **Windows:** DEC-2024, JAN-2025, TODAY (`>2026-08-28`)
- **Terms:** 14 (forex, mt5, xauusd, mql5, metatrader, scalper, xau, forex-trading, trading-bot, expert-advisor, price-action, gold-trading, prop-firm, eurusd)
- **GITHUB_TOKEN:** ✗ not set → 60 core req/hr unauthenticated

## Rate-limit degradation (critical finding)

With no `GITHUB_TOKEN`, the script's GitHub-profile-API budget (52 calls) was
exhausted by repo 180/200. The 10 repos from 181–200 that had clean emails but
no inferable name from git author or email local-part were **SKIP'd** with
"no API budget" instead of being enriched via the profile fallback.

**Observed impact:** `bionic-linux/android_external_libXau` (repo 200) had 40 clean
pairs but 0 prospects because all were skipped after API budget hit 0 at repo 179.

**Recommendation:** Set `GITHUB_TOKEN` in the cron environment to unlock 5000/hr
core API, or reduce the `repos[:200]` cap to `repos[:180]` when running unauthenticated
so the budget isn't wasted on repos that can't be enriched.

## Window yields (577 repos after pre-filter, 200 processed)

| Window | Repos found (pre-dedup) | Net-new from this window |
|--------|------------------------|--------------------------|
| DEC-2024 | ~386 (excl. rate-limited xau) | 2 (Gregory Lombardo, Ravi Rizaei) |
| JAN-2025 | ~498 | 4 (Mihir, Honey, Traden, Hang) |
| TODAY | ~371 | 2 (Kuzma, Katende) |

DEC-2024 is now **mined** — advance WINDOWS to NOV-2024 next (already patched in v3 script).

## Key technique validated

`--filter=blob:none --no-checkout` clones full commit history without blobs, so
`git log --all` captures ALL contributor emails (not just the latest commit author
as `--depth 1` would). This surfaces committers like Kuzma Shevelev
(profile API fallback) and the 5 profile-matched prospects.
