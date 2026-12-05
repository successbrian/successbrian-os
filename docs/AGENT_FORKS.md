# Agent fork record — where Altair and the CEO agent were forked from

Verified 2026-12-05 from the live checkouts on alpha (Brian's order: he needs to track
upstream changes from these exact points).

## Altair — Hermes

- Upstream: **NousResearch/hermes-agent**
- Release at the fork: **v0.20.0**, calendar tag **v2026.8.3**, release commit
  `3c27eb6234bf91b8ceee9e9071591b31e9b148cb` (2026-08-03 09:57 -0700).
- **Fork point: upstream main commit `91937a6dc3ffbbe2f3be91a500f0ecf962c4cf53`**
  (2026-08-03 17:19 -0700) — 27 commits past the v0.20.0 release tag, same day.
  Brian's own tag on that commit: **altair-baseline-2026-09-14**.
- Brian's fork: **github.com/successbrian/altair-senior-vp-agent** (checkout:
  ~/.hermes/hermes-agent). 13 of his commits on top of the baseline; HEAD at verification
  `6862a6b671` (2026-09-29, cron timeout fix). The checkout is core-patched.
- Tracking: the checkout already carries an `upstream` remote pointing at
  NousResearch/hermes-agent — upstream changes are diffed against the baseline tag.

## CEO agent (Brian's: Meghan) — OpenClaw

- Upstream: **openclaw/openclaw**
- **Fork point: upstream commit `c4987966826340590b00b6fa973684172d12300e`**
  (2026-09-16 23:14 -0700; the Slack-preamble fix, PR #150671). package.json version at
  that commit: **2026.9.4** (the in-development calendar version on main at the time).
- Brian's fork: **github.com/successbrian/openclaw** (checkout: ~/repos/openclaw),
  branch **stripped**. 3 of his commits on top in this checkout (2026-09-17, the
  strip-down plan and CEO-agent architecture docs).
- Tracking gap: this checkout has NO `upstream` remote configured (origin only). Add
  upstream = openclaw/openclaw before diffing against c49879668.

## Rule

Upstream changes are tracked FROM these two commits. Nothing upstream is adopted
wholesale; changes are vetted per change against the fork (Brian's standing doctrine,
2026-10-22) — the Hermes side already sits in CVE-2026-114463's affected range
(< v0.22.2), which is a vetting item, not an upgrade order.
