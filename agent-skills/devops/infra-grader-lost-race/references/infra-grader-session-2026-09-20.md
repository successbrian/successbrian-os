# Infra Grader Session — 2026-09-20 06:30 CDT

## Cron Run
Scheduled: `0 */6 * * *` → python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py

## Results
| Run | Output | Items Graded | Notes |
|-----|--------|--------------|-------|
| 1st | "Graded 0 items" | 0 | SearXNG returned 0 prices (empty result set) |
| 2nd | "Graded 1 items" | 1 | SearXNG returned valid market comps |

## Graded Item
- **Listing**: 823129 — "Intel Xeon E5-2697 V2 SR19H 2.7GHz 12 Core 130W LGA2011 Server CPU processor"
- **Asking Price**: $28.99
- **Market Value**: $65.59 (from SearXNG Bing engine)
- **Discount**: 55.8%
- **Tier**: **Insane** (≥40%)
- **Salvage Bonus**: +25 base (no "no ram"/"no ssd"/"no os" in title)

## Queue State (Pre-run)
```
status     | count
-----------+-------
done       | 26362
graded     | 595
pending    | 1
skipped    | 5596
```

## Key Finding: SearXNG Transient Empty Results
The `searxng_search()` function in `grade_infra_local.py` uses `engines=bing` on local Docker SearXNG (port 8891). On the first run:
- Query: "Intel Xeon E5-2697 V2 SR19H 2.7GHz 12 Core 130W LGA2011 Server CPU" (truncated to 60 chars)
- SearXNG returned results but **0 prices extracted** via regex `\\$(\\d+(?:,\\d+)?)`
- Function returned `None` → fallback `price * 1.4` would have triggered
- **But grader still reported "Graded 0 items"** — the item was not skipped, it remained `pending`

On second run (1 min later):
- Same query
- SearXNG returned results with extractable prices
- Function returned valid market value ($65.59)
- Item graded as Insane

## Distinction from Known Pitfalls
| Known Pattern | This Session |
|---------------|--------------|
| Lost race to 24/7 agent | ❌ 24/7 agent was NOT running (no dealsdesk_agent.py process) |
| Commit timing race (deal-desk-operations) | ❌ Item was visible in queue, remained visible after run |
| SearXNG volatility (infra-grader-lost-race) | ✅ But fallback would have produced Insane tier (55.8%) — item still not graded |

## Hypothesis
Possible silent exception in the grading loop (not printed because stdout/stderr not captured by cron), or transient DB lock from concurrent `infra_sourcing_engine.py` (PID 17087 was running). The `searxng_search` timeout is 15s — if Bing engine was slow, the exception handler returns `None`, fallback triggers, but something prevented the UPDATE.

**Verification needed**: Add explicit logging to `grade_infra_local.py` around the loop to catch silent failures.

## Action Items
1. [ ] Add stderr capture to cron entry: `2>&1 | logger -t grade_infra_local`
2. [ ] Consider adding `psycopg2` error handling with explicit rollback logging in grader
3. [ ] Monitor SearXNG Docker container health (`docker ps | grep searxng`)

## Related
- `infra-grader-lost-race` skill pitfall on SearXNG volatility
- `deal-desk-operations` skill "Infra Grader Timing Race" section
- `dealsdesk-ecosystem` skill references: `infra-grader-diagnostics.md`, `infra-grader-pitfalls.md`