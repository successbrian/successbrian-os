# Cycle 126 — Sep 01 2026 (cron, second run of the day)

## Summary
7 clean prospects added (status new/enriched), 2 false-positives flagged `status='bad'`.
Total options-scout people: 2,842 → 2,851.

## Clean prospects (7)
| ID | Name | Email | Repo | Path |
|----|------|-------|------|------|
| 283993225 | Roger de Mello | rogerdemello289@gmail.com | rogerdemello/theta-shepherd | manual recover (git handle `rogerdemello` → GitHub name "Roger Demello") |
| 283993227 | Nathan Adjaho | twelvedouze6@gmail.com | nathadjaho/ASMA-Agent | manual recover (handle `nathadjaho` → GitHub name "Nathan Adjaho") |
| 283993266 | Eddie Fu | eddie_fu@tamu.edu | EddieFu2145/alpacaOptionsBot | drain (full git name) |
| 283993268 | Matteo Sorge | sorge.matteo23@gmail.com | sorgematteo23-design/iv_surface_builder | drain (surname-first `Sorge Matteo` → fixed to `Matteo Sorge`) |
| 283993270 | Shehzad Ahmed | blackyellow703@gmail.com | shehzadahmed-gh/Neural-volatility-surface-forecaster | drain (full git name) |
| 283993271 | Ritik Singh | ritiksinghh23@gmail.com | Guycomo/33-projects-to-quant | drain (full git name) |
| 283993304 | Wes Jackson | c.wesjackson@gmail.com | wjatx/mandate | manual recover (handle `wjatx` → GitHub name "Wes Jackson") |

## False positives flagged bad (2)
- 283993267 **Valgard Trontheim** — `Valgard/ck_mod_settings_menu`, description "A shared in-game Options-menu screen where other mods register their settings." This is a **Crusader Kings 3 mod settings menu**, NOT options trading. The word `Options-menu` matched the `\boptions\b` whitelist token (hyphen boundary), and the space-separated blacklist `"settings menu"` did not catch the underscore/hyphen forms. → status='bad'.
- 283993269 **Dev Mockbull** — `devmockbull-commits/MockBull-Paper-Trading` (Indian F&O paper-trading simulator). Real options relevance, but the author is a **project/brand account** (`dev.mockbull@gmail.com` is a project email, commit author `devmockbull-commits` is a CI identity). → status='bad'.

## New false-positive classes (patched into drain blacklist)
`option(s)` whitelist token matched three NEW mundane senses:
1. **In-game settings menu** — "Options-menu" (CK3 mod). Existing blacklist had `"settings menu"` (space) and `"options screens"` (space) but NOT the hyphen form `"options-menu"` or the space form `"options menu"`.
2. **UI design prototyping** — "trying design options" (`volomydyr/design-canvas`). Git name `Volodymyr` (single token) was name-rejected first, but the repo itself was a false positive regardless.
3. **VPS hosting** — "Tested Options for RDP" (`hwcogd36/tokyo-windows-vps`). `options` in the sense of "hosting provider options", not options trading.

Blacklist additions: `"options-menu"`, `"options menu"`, `"design option"`, `"design-option"`, `"design options"`, `"tested option"`, `"tested options"`.

## KEY WIN — GitHub profile `name` field recovery for single-token handles
When the git author name is a single-token handle (rejected by `normalize_name`), query
`GET /users/{handle}` and use the profile **`name`** field (not `email`, which is always null).
This recovered 3 of 7 clean prospects this cycle with 100% confidence:
- `rogerdemello` → "Roger Demello" (also bio: "SDE AI/ML Engineer")
- `nathadjaho` → "Nathan Adjaho" (bio: "Software Engineer … AI Systems Builder")
- `wjatx` → "Wes Jackson" (bio: "Specifications for trust and authority in agentic systems")

Do this BEFORE giving up on a handle-named candidate whose repo is options-relevant. Contrast:
`hbchoi0917` (name=null) and `ol1ak5` (name=null) had no recoverable name → correctly skipped.

## Workflow
Two-pass shallow-clone harvest:
1. Pass A window `pushed:>2026-09-01T00:00:00Z`, 8 angles → 36 repos, 5 fresh emails, all name-rejected.
2. Pass B window `pushed:>2026-08-31T12:00:00Z`, 12 diversified angles → 83 repos, 52 candidates, 24 fresh, 6 drained + 2 manual profile-recoveries.

Total this cycle: 9 new people rows (7 clean + 2 bad), consistent with 2,842 → 2,851.
