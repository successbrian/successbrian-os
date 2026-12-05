# Cycle 134 — Sep 02 2026 (cron, ~01:33 UTC)

## Summary
0 net-new inserts. Pool saturation confirmed: 25 shallow-clone candidates from 43 fresh repos, all filtered out by email-dedup (19 already in DB) + name rejection (6 single-token handles with no profile `name` recovery).

## Window
- Main pass: `pushed:>2026-09-01T19:00:00Z` (after cycle 133's ~18:35 UTC run). Ran ~01:33 UTC Sep 02.
- Supplementary pass: 10 additional search angles (`options trading`, `tastytrade`, `csp`, `strangle`, `put selling`, `theta`, `volatility trading`, `spy options`, `0dte`, `alpaca trading` pushed:>2026-09-01T19:00:00Z) → 137 new repos, 13 shallow-cloned after filtering.

## Shallow-clone results (43 repos total)
- 19 candidates from first batch (30 repos)
- 6 candidates from supplementary batch (13 repos)
- 18 repos skipped: blocked domains (github-actions[bot], users.noreply.github.com, etc.)

## Inserted — none
All 25 candidates resolved to either:
- **Email already in DB (19):** rob.grzesik@gmail.com, lshane1985@gmail.com, kieranhollowayfnci@outlook.com, babypig2016@yahoo.co.jp, chaogong@yahoo.com, rishabhbhangale@gmail.com, JavaidButt009@gmail.com, riccardo.silingardiseligardi@gmail.com, spencer.tomj1@gmail.com, dildarrana555@gmail.com, liu xie, haiyunsky, Vivek0x6b, hogri, Rishabh Bhangale, Muhammad Javaid Butt, riccardosilingardi, Thomas Spencer, ranazain9
- **Name rejected by normalize_name (6):** Shannonhomeward768, Throbthryothorus5990, Qyxlor, rishi112805, capthreskiornis694 (all single-token handles), gregorian-09/mqt-microstructure (repo filter — market microstructure, not options)

## Name-recovery attempts
- GitHub profile `name`-field queried for Shannonhomeward768, Throbthryothorus5990, Qyxlor, rishi112805, capthreskiornis694 — all returned `name=None`
- `recover_name_from_email` could not split concatenated local-parts (no dots/underscores/camelCase boundaries)

## Key finding: harvest/drain JSON key mismatch
Custom shallow-clone script emitted `author_name` key, but `drain_netnew_reserves.py` expects `name`. This caused `c.get("name", "")` to return empty string for all 25 candidates, producing `SKIP name: ''` lines. The emails were actually fresh for 6 candidates, but the name-key mismatch masked them. **Workaround applied:** renamed `author_name` → `name` in JSON before re-running drain. **Proper fix:** standardize all harvest scripts to emit `name`.

## Verification
- `verify_drain_functions.py`: all 34 checks PASS
- options-scout total: **2,897** (unchanged)

## Pool saturation
- 6.5-hour fresh window produced 0 net-new
- Most fresh repos are either bot-only commits or solo-dev handle-named accounts
- `pushed:`-filter remains the only net-new source, but yield is now 0 per cycle
- Future yield requires either (a) genuinely new repos with real-name authors, or (b) new source channels (Discord, newsletters)
