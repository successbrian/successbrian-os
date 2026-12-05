# Sep 16 2026 — Crypto Scout Saturation Findings

## Saturation Wall (CONFIRMED)
- DB now has 905K+ crypto leads
- `crypto_scout_midsize_v2.py` with `stars:10..100` found 0 net-new leads in a full 269-repo cycle — all candidates were duplicates
- The `stars:10..100` range is exhausted

## Break-Through Strategy
To find new leads, expand beyond the exhausted range:
- Lower star ranges: `stars:1..50`, `stars:1..20`, `stars:1..5`
- More categories: solana, cosmos, polkadot, layer2, nft, gaming, dao
- Each category expansion is expected to yield 3-5 net-new leads before saturation hits again

## Atom Feed Failure
- `crypto_scout_midsize_v2.py` Atom+patch method returned "no commits" or "no valid authors" for ~80% of processed repos
- Sep 16 test: 269 repos processed, only 5 valid candidates found
- Direct `git clone --depth 1` + `git log --format='%H %an <%ae>' -N` is significantly more reliable (~80% valid author extraction rate vs ~5% for Atom+patch)

## Cron Mode Constraints
- `execute_code` BLOCKED for subprocess calls (curl|python3 pipe)
- All extraction scripts must run via `terminal` tool directly
- Python scripts that call subprocess.run(curl) internally also fail — use shell scripts or pure curl+psql chains instead

## Schema Corrections
- `people.people` uses `created_date` (not `created_at`)
- `people.emails` uses `created_at`
- `second_brain` lives in `ecosystem_central.altair`, not `altair` DB as SOUL.md states

## Session Confirmed Results (see also)
- **`references/sep16-2026-session-confirmed.md`** — Full Sep 16 session results: 10 leads inserted (IDs 290638031-290638040), 12 repos cloned, methodology validated, ecosystem distribution, quality scoring details.
