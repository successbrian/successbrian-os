# Bank #51 — Mass Follow-up, Round 2 (Aug 27, 2026)

**Context:** Scheduled cron. Continued bank #50's follow-up tail — HN Algolia
phrase searches returned 6 fresh candidates, but 9/10 emails were already in
people_unified (DB saturated at 8,053 → 8,060 credit-scout rows). Pivoted to
the zero-cost bank #51 follow-up on the same 161 cached GitHub clone dirs.

## Method
Reused `/tmp/credit_scout_50_bank.json` (161 owner/repo pairs). Walked the
sorted grade>=2 candidate list, skipped the first 22 already-inserted (12 from
bank #50 + 10 attempted in this cycle's first pass + 1 successful insert), and
inserted 7 clean grade-3 leads before the cycle ended.

**Cycle runtime:** ~55s for the full git-log sweep + dedup + 7 inserts.

## Result: 7 clean grade-3 leads (cap reached, 3 rejected post-insert)

| id | name | email | repo |
|----|------|-------|------|
| 271038502 | Abhijit Menon-Sen | abhijit@menon-sen.com | gollum/gollum |
| 271038647 | Dan Xu | accounts@dxuuu.xyz | apache/trafficserver |
| 271038649 | A. Stoewer | adrian@stoewer.me | grafana/grafana |
| 271038650 | AJ Johnson | aj@ajohnson.tech | forem/forem |
| 271038651 | Alexander Greiner-Baer | alex+asterisk@greiner-baer.de | asterisk/asterisk |
| 271038654 | Audrey Kon | audz@kon.sg | medusajs/medusa |
| 271038655 | Bartol Deak | b@bdeak.net | prometheus/prometheus |

## Rejections (NEW patterns — see post-insert-verification-checklist addendum)

| id | name | email | repo | Reason for rejection |
|----|------|-------|------|----------------------|
| 271038648 | Action Bot | action@synapse.bot.com | matrix-org/synapse | **bot-as-a-service domain** — `synapse.bot.com` is a hosted bot platform, not a person. Add `bot.com` (and other `<x>.bot.<tld>`) to bad-domain list. |
| 271038653 | Atom Edoceo | atom@helium.edoceo.lan | evergreen-library-system/Evergreen | **`.lan` multi-label TLD** — was caught by the single-label `.local` check but not by the multi-label `.lan` check. Need `email.endswith('.lan')` and `'.lan' in dom` checks. |
| 271038652 | Allen Br | allen@brinkirn.xyz | forem/forem | **single-letter surname** — looks synthetic. "Allen Br" = first name + initial, no real last name. Add heuristic: reject if `len(last.strip()) == 2 and last.endswith(last[0])` (pattern: Letter+Letter where they're different but it's clearly truncated). |

## Notes for future cycles

- **The bank-follow-up pattern is the proven zero-cost path** when DB is saturated.
  55s for 7 inserts, no GitHub API calls, no clones. Run this whenever HN Algolia
  returns net-new yield <2 per cycle.
- The follow-up tail still has ~5,000+ grade>=2 candidates un-inserted across the
  161 cached dirs. Future bank #52+ runs can keep yielding grade-3 with the same
  `/tmp/credit_scout_50_bank.json` driver, no re-clone needed.
- The cap=10 default is good for cron runtime predictability; can bump to 25 if
  runtime budget allows.
- `alex+asterisk@greiner-baer.de` is the **second confirmed** `+folder` alias
  pattern in the founder-grade tail (after `avery+github@gottesman.family` in
  bank #50). Both kept as inserted; strip the `+suffix` only at send time.

## JUNK_EXTRA additions for next cycle
```python
# New junk tokens from bank #51
"action",        # matches "Action Bot" in action@synapse.bot.com
"bot",           # the .bot.com/.bot.<tld> TLD component
"synapsebot",    # bot service domain
"brinkirn",      # synthetic single-letter-surname domain
"edoceo",        # .lan internal network
"helium",        # the local host
```
