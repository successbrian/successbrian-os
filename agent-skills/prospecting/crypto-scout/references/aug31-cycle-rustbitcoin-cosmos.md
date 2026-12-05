# Aug 31, 2026 — Rust Bitcoin + Cosmos App-Chain Expansion Cycle (DB 1892→1902)

## Why this cycle
Collision rate had climbed to ~45% (Aug 31 cycle #3), well past the 25% expansion
trigger. The SKILL.md saturation-mitigation path called for mining the Rust
Bitcoin ecosystem + Cosmos app chains. This cycle added 8 fresh repos to the
`REPOS` list in `crypto_scout_targeted_cycle.py` and ran the production script.

## New repos added (all public, all cloned, all productive — zero auth-gated)
| Repo | Authors | Valid names |
|------|---------|-------------|
| rust-bitcoin/rust-bitcoin | 101 | 41 |
| lightningdevkit/rust-lightning | 61 | 28 |
| lightningnetwork/lnd | 54 | 32 |
| Blockstream/electrs | 16 | 12 |
| osmosis-labs/osmosis | 6 | 3 |
| CosmosContracts/juno | 16 | 12 |
| akash-network/node | 6 | 5 |
| evmos/evmos | 5 | 3 |

New-repo contribution: ~136 valid names (the single largest fresh yield source in
the cycle, offsetting the still-saturated legacy Bitcoin repos).

## Cycle results
- 46 target repos → 45 cloned (`galacticcouncil/galacticcouncil` still 404)
- 1,551 valid candidates (432s clone phase — 8 extra repos added ~30s vs the
  prior 38-repo cycle)
- 698 after email dedup (853 dupes) → 686 intra-dedup
- 373 after name collision (313 collisions, ~45% rate) → 353 after name dedup
- 10 selected → 10/10 verified via independent JOIN
- IDs 281996374–281996383. DB total 1892→1902.

## Selected leads (audit trail)
Chuks Agbakuru, Zoe Faltibà, Oleksandr Fedorenko (blockstream.com), Carla
Kirk-Cohen, Oleg Kubrakov, Guillermo Paoletti, Jared Tobin (jtobin.io),
jules goullée, Alex van der Vegt (vegtmedia.com), Sylvain Baronnet.

## Lingering items (not cleaned this cycle — flagged, not silently "clean")
- Pre-existing mangled row `281009487` = "Theodore Jr" (`last_name='Jr'`) from a
  pre-Aug-31-fix cycle. Has 1 email (`trcjr@stupidfoot.com`) + 1 task attached.
  Needs surname-recovery `UPDATE`, NOT a blind cascade delete (27+ FK constraints).
  Left untouched.
- "Alex van der Vegt" → parser drops the "van der" middle (→ "Alex Vegt").
  Pre-existing `parts[0]`/`parts[-1]` limitation; email is real.
- "Zoe Faltibà" / "jules goullée" carry precomposed accents (à/é) — cosmetically
  imperfect but valid. `norm()` NFKD+ascii handles dedup; raw insert keeps the
  accent. Not a blocker.

## Verification technique (reusable)
To verify a script edit without triggering module-level side effects (this script
runs `os.makedirs(TMP_DIR, exist_ok=True)` at import), use `ast.parse` for syntax
+ `ast.literal_eval` on the `REPOS` `ast.Assign` node to extract the list without
executing it, then `importlib.util.spec_from_file_location` to load the module and
call `parse_author_name` directly against suffix/name cases. Wrote the harness to
`/tmp/hermes-verify-*.py`, ran it (`ALL CHECKS PASSED`, exit 0), deleted it.
