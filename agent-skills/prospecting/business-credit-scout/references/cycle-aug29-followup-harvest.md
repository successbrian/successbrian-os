# Aug 29 Follow-Up Harvest Cycle

## Approach
Ran `credit_scout_followup_harvest.py 15` — the zero-cost cache-driven harvest
that auto-discovers all `/tmp/bizcredit_repos*` clone dirs and re-runs the v3
filter chain + founder-grade gate against their cached `.git` history.

## Results
- 161+ cached clone dirs auto-discovered across banks #3–#51
- 34,798 unique valid emails extracted from git logs
- 6,309 founder-grade candidates (grade≥2)
- 15 inserted (MAX_INSERT=15), all Grade-3 (surname-in-personal-domain)
- 230 skipped as already-existing (email dedup gate)

## Inserted (ids 277817991–277818005)
```
277817991  Christopher Henn       chris@chrishenn.net          [grade 3]
277817992  Chris Moos             chris@chrismoos.com           [grade 3]
277817993  Chris Short            chris@chrisshort.net          [grade 3]
277817994  Chris Howey            chris@howey.me                  [grade 3]
277817995  Chris Mcfarlen         chris@mcfarlen.us             [grade 3]
277817996  Chris Rienzo           chris@rienzo.com              [grade 3]
277817997  Christopher Rienzo     chris@rienzo.net              [grade 3]
277817998  Christopher Rosset     chris@rosset.org.uk           [grade 3]
277817999  Chris Tooley           chris@tooley.com              [grade 3]
277818000  Christian Johansen     christian@cjohansen.no        [grade 3]
277818001  Christian Groschupp    christian@groschupp.org       [grade 3]
277818002  Christian Jonak        christian@jonak.org           [grade 3]
277818003  Christian Kuehnke      christian@kuehnke.de          [grade 3]
277818004  Christian Zuckschwerdt christian@zuckschwerdt.org    [grade 3]
277818005  Christof Efkemann      christof@efkemann.net         [grade 3]
```

## Notes
- This is the **zero-cost default cycle** — no network clones, reuses cached `.git` dirs.
- Grade-3 tail is thinning but still yields 10–15 per full-cache sweep.
- Cache is ephemeral (`/tmp/bizcredit_repos*` may be pruned between days).
  If cache is empty, re-clone the high-yield surviving repos before harvesting.
