# Cycle 119 — Aug 31 2026 (cron): sort=stars pass + new false-positive whitelist matches

**Result:** 16 net-new people inserted (11 clean, 5 bad-flagged). DB 2,749 → 2,765.

## Two search passes — sort matters more than date window

Pass 1 (`pushed:>2026-08-20`, `sort=updated`): ~180 fresh repos → only **3 clean** prospects.
Pass 2 (`pushed:>2026-08-25`, `sort=stars`): 105 candidates → **11 clean** prospects.

**Lesson:** for fresh-repo shallow-clone harvesting, `sort=stars` surfaces *established* devs
(multi-★ repos whose owners use real names) while `sort=updated` surfaces the same solo-dev
handle-named repos that dominated cycles 116–118. When the updated-sorted pool is exhausted of
clean names, re-run the same angles with `sort=stars` — it's a distinct candidate set.

## New false-positive whitelist matches (flagged bad this cycle)

The `is_repo_relevant` whitelist matches substring via `\b` word-boundary, but two NON-options
repos slipped through because their descriptions contained whitelist tokens in unrelated senses:

1. **`call` → "calls dashboard"** — `iakshayrathee/AI-Hiring-Reachout-Assistant` (hiring app with
   a "calls dashboard"). "call" matched. NOT options. → flagged bad.
2. **`wheel` → "wheel timer"** — `lolaf-org/ringos` (Java lock-free ring buffers with a "hashed
   wheel timer"). "wheel" matched. NOT options (concurrency library). → flagged bad.

Both are REAL people with real emails, but wrong niche — do NOT let these tag `options_trading`.
Also flagged: `JM_NGINX_TUNNEL` → "Jm Tunnel" (infra handle artifact), `Edelmira Wrvhl` (garbled
vowelless surname recovered from `edelmira.wrvhl@`), and `Trading System <trading@local.dev>`
(placeholder git identity).

## Clean prospects (11)

Ricardo Guzman, Nagendra Kondrapu, Bhavya Shah, Rebekah Adams (recovered from a `SKIP repo`
underscore-name false negative via manual insert), Alessandro Visciani, Manas Vudugula, Samhith
Agganna, Raphael Coelho, Raeid Saqur, Cody Chen, Khang Pham.
