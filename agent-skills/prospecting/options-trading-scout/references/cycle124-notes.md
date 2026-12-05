# Cycle 124 — Aug 31 2026 (cron, 23:33 UTC): two new false-positive classes + a whitelist false-negative

**Result:** 10 clean net-new + 2 bad-flagged. DB 2,809 → 2,821 (12 rows, 2 flagged bad).

## What ran

Two-pass shallow-clone harvest (both via a single ad-hoc `/tmp/osc124*.py` script reusing the
`drain_netnew_reserves.py` filter logic):

- **Pass 1** (`pushed:>2026-08-31T16:00:00Z`, 10 `sort=updated` angles): 83 unique repos → 82
  candidates → 6 auto-inserts (3 clean, 3 later flagged bad/fixed).
- **Pass 2** (`pushed:>2026-08-27`, 8 `sort=stars` angles): 101 unique repos → 80 candidates →
  **0 auto-inserts** (`fresh=11`, all SKIP name/repo). sort=stars is now exhausted too.

## Clean prospects (10)

Auto-inserted: Gino Llerena (voltaic-alpha), Priyansh Shah (slippage-desk), Albert Alcance
(glassbox-ai-quant).

Manual recoveries (7): Riccardo Silingardi (name fixed from garbled `Silingardiseligardi`,
handle `riccardosilingardi` confirms), Isaac Elwin (`isaacelwin`→concatenated), TK Chang
(repo false-negative, below), Roland Gemayel (`rolandgemayel`→concatenated), Giorgos
Charalambous (`gcharalambous120`→`g`+`charalambous`, handle `GiorgosChar01` supplies first
name), Aatreyo Bhattacharya (`aatreyobhattacharya2019`→concatenated), Chandra Shekar
(`chandrashekar974047`; git name was `Chandra Shekar B S`, dropped the `B S` initials).

## Bad-flagged (2) — NEW false-positive classes

1. **Codex Automation <codex-automation@openai.invalid>** — AI-agent commit identity using the
   RFC 2606 reserved `.invalid` TLD. `2raymondlee/options-dashboard-public`. Slipped past
   `is_valid_email` because `.invalid` was not in the hostname-TLD set.
2. **Johnathan Ahdout <johnathan@dynamic-oit-ip4-wifirestricted03-10-48-54-229.princeton.edu>** —
   campus WiFi DHCP transient hostname (Princeton `dynamic-oit-ip4-wifirestricted…`). The
   person is real (math major, quant research) but the email is unreachable. Slipped past the
   machine-hostname block (`eduroam`/`dhcp`/`mynetworksettings`) because this is a NEW campus
   DHCP token pattern.

## Fixes applied to drain_netnew_reserves.py

- Added `invalid` to the machine-hostname TLD rejection set (catches `.invalid` placeholder
  domains used by AI-agent commit identities).
- Added `dynamic-oit`, `wifirestricted`, `dynamic-ip`, `ip4-wifi` to the hostname-signal block
  list (catches campus WiFi DHCP transient hostnames).

## New whitelist FALSE-NEGATIVE — camelCase repo names

`TK-Chang239/BlackScholesVolDashboard` was SKIPped as `SKIP repo` even though it is a legit
Black-Scholes volatility dashboard. Root cause: the `is_repo_relevant` whitelist uses
`\b` word-boundary regex, and `\bvol\b` does NOT match the `Vol` embedded inside the camelCase
single-token repo name (no word boundary between `BlackScholes` and `Vol`), and the repo had an
empty description. The name filter passed (`TK Chang`), so it reached the repo check and died
there. **Recovery:** manually inserted `TK Chang <tkthebro@gmail.com>`. When a SKIP-repo line
surfaces a repo whose *name* is clearly options-related but camelCase-concatenated (no
separators), read it manually — the word-boundary whitelist will miss it.
