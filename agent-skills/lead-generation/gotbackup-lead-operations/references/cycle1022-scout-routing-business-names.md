# Cycle #1022 — scout_routing Business-Name Leads

## Problem
`scout_routing` source returned business-chain leads with geo markers in the `last_name` field:
- `232213636`: `"Lifetime Fitness Edina"` → `edina@lifetimefitness.com`
- `232213635`: `"CorePower Yoga Edina"` → `edina@corepoweryoga.com`
- `232213641`: `"Whole Foods Edina"` → `edina@wholefoods.com`
- `232213640`: `"Snap Fitness Edina South"` → `edinasouth@snapfitness.com`

These passed the `is_garbage()` filter because:
1. `first_name` is a single word (`"Lifetime"`, `"CorePower"`, etc.) — passes `' ' in first` check
2. `last_name` contains a space (`"Fitness Edina"`) — but `ORG_TOKENS` did NOT contain `fitness`, `yoga`, or `foods`

## Fix
1. Added `fitness`, `yoga`, `foods` to `ORG_TOKENS` in cycle script
2. Blocklisted all 4 IDs in `BLOCKLIST`
3. Stripped the 4 bad rows from `leads-found.md` and updated `existing_ids.txt`

## Pattern
When a source returns records where `last_name` is actually a business name + geo marker, the `ORG_TOKENS` set is the critical filter. Always include the most common business-category words for that source's vertical.

## Verification
- `is_garbage('Lifetime', 'Fitness Edina')` → `True`
- `is_garbage('Doris', 'Berry')` → `False`
- `leads-found.md` verified: 2,598 unique rows, 1 header, 1 footer, no bad business IDs
- `existing_ids.txt` syncs exactly with `leads-found.md`
