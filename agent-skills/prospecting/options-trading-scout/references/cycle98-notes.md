# Cycle 98 — Aug 27, 2026 (Deep GitHub Vol-Surface Harvest)

## Yield

- **13 clean net-new** (17 raw inserted, 4 false-positives invalidated post-review)
- DB: 2141 → 2158 people (options-scout)
- Emails: 2125 → 2143
- IDs inserted: 271228928–271228942 (15) + 271229019–271229020 (2) = 17 total
- IDs invalidated: 271228928 (Aarchi Chatgpt), 271228931 (Solution Funda), 271228934 (Steam Gamesrindia), 271228941 (Corporate Miou)

## Method

1. **YouTube video-description sweep blocked** — 429 RESOURCE_EXHAUSTED. `youtube.googleapis.com/search_list` quota hit `100` units/day on consumer project_number 478323558736. The cycle 97 sweep earlier today burned through it. Pivoted to GitHub deep harvest as fallback.
2. **Deep GitHub harvest** — 10 search angles × pages 3-8 (skipped p1-2 which were mined by cycles 95-97). Created `/tmp/harvest_deep_vol_surface.py` (adapted from `harvest_cycle96.py`) starting at `start_page=3`.
3. **Two-pass drain** — cap=15 first pass (15 inserted) + cap=15 second pass (2 more). 3rd pass hit saturation (0 fresh).
4. **Post-review cleanup** — 4 obvious false positives caught in a 30-second review: Aarchi Chatgpt, Solution Funda, Steam Gamesrindia, Corporate Miou. These are handle-artifact names paired with single-segment dotted gmail aliases that the `normalize_name` function accepted as valid. `UPDATE people.people SET status='invalid' WHERE id=...` + `UPDATE people.emails SET validation_status='invalid' WHERE person_id=...` (NOT DELETE — cycle 90 pitfall).

## Net New Clean Prospects (13)

| Name | Email | Repo |
|------|-------|------|
| Uskonark Gupta | uskonark.gupta@gmail.com | konark20/Volatility-Surface-Modeling-SVI |
| Shivam Aggarwal | sa070913@gmail.com | konark20/Volatility-Surface-Modeling-SVI |
| Laura Anedda | laura.anedda01@gmail.com | laura-anedda/bsm-option-pricer |
| Masoom Kc | masoom.kc@gmail.com | MasoomChoudhury/dhanhq-agent-skill |
| Maxmilion Mirai Carr | maxmilion.carr05@gmail.com | MaxmilionCarr/Capital-Markets-Data-Engine |
| Ravish Kumar Tiwari | ravis@rmoney.com | Newton2025/rmoney-xts-market-data-client |
| Yash Ecs | yash.ecs@gmail.com | MEMEO-PRO/kotak_neo_terminal |
| Dhruv Suresh | dhruv.suresh2@gmail.com | duresh08/yfinance-option-chain |
| Richard Lam | richard.lam@procurify.com | richlamdev/dependabot-slack |
| David Kinsfather | david.kinsfather@gmail.com | davek42/jesse-option-viewer-tui |
| CHOKSI OM CHIRAGBHAI | omchoksi108@gmail.com | OMCHOKSI108/FastAPI-Stock-data- |
| Jake Chapa | jakechapa@gmail.com | SnakeO/coinglass-python |
| Silvestri Lorenzo | lorenzo.silvestri@enel.com | taskyace/crypto_bybit_option_chain_scheduler |

## Pitfalls Found

### P1: YouTube Data API v3 has a hard 100-units/day quota on `search.list`

**The cycle 97 YouTube video-description sweep burns ~10-15 quota units per run.** The default daily quota on the consumer project (`project_number:478323558736`) is 100 units for `defaultSearchListPerDayPerProject`. After one cycle 97 sweep, the next run on the same day hits:

```
HTTP 429 RESOURCE_EXHAUSTED
"quota_metric": "youtube.googleapis.com/search_list"
"quota_limit_value": "100"
"quota_unit": "1/d/{project}"
"reason": "rateLimitExceeded"
```

**Always check YouTube quota before committing to the video-description sweep.** The 100-units/day limit is per-project, not per-key — even with a different key on the same GCP project, you'd still hit it. Workarounds:
- (a) Wait until midnight PT for the quota to reset
- (b) Pivot to GitHub deep harvest (cycle 98 fallback) — p3-8 of vol-surface angles still yields
- (c) Use a different GCP project (requires API key rotation — not a cron-friendly path)

### P2: Handle-artifact names + generic gmail aliases slip past `normalize_name`

Four false-positives made it through the drain script's name normalization:
- `aarchi.chatgpt@gmail.com` → "Aarchi Chatgpt" (ChatGPT handle artifact, not a real person)
- `solution.funda@gmail.com` → "Solution Funda" (generic gmail alias for "Solution Foundation")
- `steam.gamesrindia@gmail.com` → "Steam Gamesrindia" (Steam branding + region handle)
- `corporate.miou@gmail.com` → "Corporate Miou" (generic "corporate" + handle "miou")

These all passed the cycle 96 `recover_name_from_email` 2-segment dotted pattern (`aarchi.chatgpt` → "Aarchi Chatgpt"), and `normalize_name` accepted them as multi-word names with no digits, no blocked tokens.

**Proposed fix (not yet applied — needs verify_drain_functions.py regression):** add `chatgpt`, `funda`, `gamesrindia`, `miou`, `corporate`, `steam` to `BAD_NAME_TOKENS` in `drain_netnew_reserves.py`. Any name with one of these tokens in the surname position should be rejected.

**Mitigation until patch lands:** always do a 30-second post-review of the inserted batch and `UPDATE people.people SET status='invalid'` on obvious handle/brand artifacts.

### P3: Confirmed: invalidate post-insert via UPDATE not DELETE

When false-positives are caught after drain, use:
```sql
UPDATE people.people SET status='invalid' WHERE id IN (271228928, 271228931, 271228934, 271228941);
UPDATE people.emails SET validation_status='invalid' WHERE person_id IN (271228928, 271228931, 271228934, 271228941);
```

`DELETE FROM people.emails WHERE person_id=...` FAILS with FK cascade on `people.pipelines.email_id` (FOR KEY SHARE). The `people.emails` table has NO `status` column — its neutralize column is `validation_status`. Both confirmed across cycles 90, 72, and 98.

### P4: Deep harvest (p3+) is still productive on the vol-surface frontier

The saturation signal is `fresh < 10`, not `count = 0`. Cycle 98 went to p3-8 on 10 angles and got:
- `implied volatility surface` p3-5: 36 repos
- `vega greeks options` p3-6: 48 repos
- `option chain api` p3-8: 72 repos
- `options greeks` p3-5: 36 repos
- `options greeks dashboard` p3-5: 36 repos
- `volatility surface svi` p3-4: 24 repos

`option chain api` is the most productive remaining frontier — 72 repos at p3-8 with ~30% mined, ~50 clean remaining.

## Next Cycle Recommendations

1. **YouTube quota resets ~midnight PT** — re-run cycle 97 video-description sweep on day +1 with rotated terms (`monthly options income` / `option selling tutorial` / `premium selling strategy` / `naked put selling` / `iron condor income`).
2. **GitHub deep p6+ on `option chain api`** — most productive remaining frontier (~50 clean estimated).
3. **Re-mine `wilsonfreitas/awesome-quant`** — accrues contributors fastest (cycle 34 finding), more PRs have landed since cycle 96.
4. **Apply cycle 98 P2 fix** — add `chatgpt`/`funda`/`gamesrindia`/`miou`/`corporate`/`steam` to `BAD_NAME_TOKENS` in `drain_netnew_reserves.py` before next drain.
