# Strict-Quality Pass + Older-Repo Real-Email Gold Mines (Aug 31 #2)

## When to use
When the main `crypto_scout_targeted_cycle.py` run inserts pseudonyms/junk, run a
strict-quality pass instead of re-running the full 55-repo clone (~450s). The main
cycle's selection (ProtonMail priority + alphabet diversity) can surface git handles
as if they were people. A strict pass re-derives candidates from a small set of
Older repos and applies tighter name/email validation.

## The two failure modes this fixes
1. **Pseudonym selection** — handles with real Proton emails ("Lnky Lu"
   <tonylu716@protonmail.com>, "Mr. Me0w" <mrme0w@protonmail.ch>) and title/generic
   names ("Agent User", "yuki akiyama") pass email validation but are NOT real names.
2. **noreply.github.com proxy emails** — established org repos
   (OpenZeppelin/foundry/MetaMask) have "keep email private" enabled, so commit
   `author.email` is `12345678+handle@users.noreply.github.com` — NOT deliverable.
   Any extractor MUST reject `noreply`/`users.noreply`/`github` in the domain.

## Older repos yield REAL emails (pre-2017)
Contributors who committed before GitHub's privacy proxy (~2017) used real personal
emails. These are the highest-real-name-yield unmined pools:

| Repo | strict-valid names |
|------|-------------------|
| vertcoin/vertcoin | 605 |
| peercoin/peercoin | 421 |
| dogecoin/dogecoin | 280 |
| monero-project/monero | 96 |
| namecoin/namecoin | 43 |
| dashpay/dash | 15 |

**⚠️ ACTION REQUIRED:** `peercoin/peercoin`, `vertcoin/vertcoin`, `namecoin/namecoin`,
and `dashpay/dash` are NOT yet in the main script's `REPOS` list (only in the strict
supplement). Add them to `crypto_scout_targeted_cycle.py` `REPOS` so the next cycle
mines them automatically. They are the largest unmined real-name pools.

## Strict validation rules (reusable)
- **Name:** reject any token that is title/generic/anonymous (`mr/ms/mrs/dr/prof/
  miss/sir/agent/user/lnky/me0w/unknown/anonymous/nobody/someone/your/name/test/
  ghost/void/null/none/root`); reject any token containing a digit (leetspeak);
  require BOTH first and last token to start with an uppercase letter.
- **Email:** reject role prefixes (`admin@/info@/support@/...`); bot domains
  (`github.com`, `users.noreply.github.com`); low-signal providers (`@qq.com`,
  `@foxmail.com`, `@88.com`, ...); corporate (`@google.com`, `@microsoft.com`,
  `@example.com`, ...); numeric-suffix burner local-parts (`\d{5,}$`); and
  `.local/.lan/.internal/.test` TLDs.

## Junk-row cleanup (cascade delete order)
`people.people` has 27+ FK constraints, most `NO ACTION` — a plain `DELETE` fails on
the first violated FK. Use this order inside one `BEGIN; ... COMMIT;`:
1. `DELETE FROM people.tasks WHERE person_id IN (...);`
2. `DELETE FROM people.emails WHERE person_id IN (...);`
3. `DELETE FROM people.people WHERE id IN (...);`
The first FK error names which other table still references the ids — add that
`DELETE` before retrying.

## Re-runnable script
`scripts/crypto_scout_strict_supplement.py` is the turnkey strict pass (14 older
repos, strict name+email filters, targeted email dedup, CTE insert, verify).
Run: `python3 crypto_scout_strict_supplement.py > /tmp/cs_supp_$(date +%s).log 2>&1`
