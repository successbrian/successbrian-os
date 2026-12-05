# Cycle 118 — Aug 31 2026 (cron): shallow-clone breakthrough for fresh repos

**Result:** +9 good prospects, 1 bad-flagged (DB 2,739 → 2,749).

## What changed

Deep-clone pool was exhausted (cycle 114 confirmed). The only remaining yield angle is
`pushed:>YYYY-MM-DD` filtered searches. But fresh repos are structurally different from the
deep-clone era: they're mostly **solo-dev projects** and **forks**, not large contributor pools.

## The failure that prompted the pivot

Ran the standard deep-clone harvest (`deep_clone_harvest.py`) across 24 fresh repos. Result: **6
candidates** — and several repos showed `Total unique authors` counts of 37,254 / 3,279 / 2,437,
which turned out to be *author-lines* (every commit), not unique authors. Forks pulled in their
entire upstream history; the fork owner's own personal commit was buried and the aggressive
`is_valid_email`/`normalize_name`/`is_repo_relevant` filters rejected nearly everything.

## The pivot: shallow clone

```bash
git clone --depth 1 --quiet "https://github.com/OWNER/REPO.git" /tmp/dir
git -C /tmp/dir log -1 --format='%an|%ae'
```

`--depth 1` fetches only the tip commit → the owner (for solo repos) or the latest committer.
Yield: **217 fresh repos → 172 shallow candidates → drain inserted 9 clean prospects.**

## Discovery

- 10 search angles (`options trading`, `options greeks`, `covered call`, `wheel strategy options`,
  `theta options`, `iron condor`, `options backtest`, `black scholes options`, `max pain options`,
  `gamma exposure`) × `pushed:>2026-08-10`, 1 page each (30/page), `sort=updated order=desc`.
- 231 repos returned, 217 not in the harvested list (318 harvested repos already).
- `api-evangelist/*` repos (Kin Lane's API-surface profiles) are noise — skip the owner.

## Placeholder-identity bug found + fixed

`"Your Name"` (unconfigured `git config user.name`) passed `normalize_name` (two 2-char alpha
words) and was inserted as person 282005563. Worse, the within-run name dedup merged a SECOND
unrelated placeholder-named author (`aarav-quant/options--pricing--library`) into the same row.
Fix: added `"your name"`, `"unknown unknown"`, `"unknown"` to `BLOCKED_NAMES`; flagged the
surviving row `status='bad'`.

## Clean prospects (9, ids 282005564–282005572)

Dw Zunnenberg (dw.zunnenberg@gmail.com), Sebastian Lueneburg (se-l@gmx.de), Armin Gsn
(armin.gsn@gmail.com), Anshika Singh (anshikasinghh504@gmail.com), Nicolas Udumyan
(nicolas.udumyan@gmail.com), George Bresnahan (george.bresnahan@outlook.com), Charlie Yan
(silkcodex@gmail.com), Marius Mothe (marius.mothe@gmail.com), Matteo Shafer (matteo.shafer@gmail.com).

## Lesson

For the post-saturation era, **shallow clone is the primary harvest tool for fresh repos**; deep
clone remains correct only for genuinely large high-star repos (500+ contributors). Re-order the
workflow: search `pushed:` → shallow-clone every unharvested result → drain.
