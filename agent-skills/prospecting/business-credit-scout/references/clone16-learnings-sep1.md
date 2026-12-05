# clone16 Learnings — Sep 1, 2026

## Bug Fixes

### `is_edu_gov` multi-part TLD exact-match bug
`dom.endswith('.' + t.lstrip('.'))` fails for exact-match TLDs like `gob.mx` because it requires a subdomain prefix.
**Fix:** `dom == t_clean or dom.endswith('.' + t_clean)` where `t_clean = t.lstrip('.')`.

### Missing `.bot.com` filter
Bot-as-a-service emails like `action@synapse.bot.com` were not rejected.
**Fix:** Add `dom.endswith('.bot.com') or '.bot.' in dom` guard to `valid_email()`.

## Name Parsing Behavior

### Two-token email local does NOT trigger surname-first swap
`hajdu.patrik@gmail.com` parses as `('Hajdu', 'Patrik')`, not swapped.
The swap only fires when the email local exactly matches the last display-name token.
Post-insert `git log` grep is the safety net for family-first-order names.

## Verification Pattern

### Ad-hoc unittest from `/tmp`
Run verification scripts with `python3 -B /tmp/hermes-verify-<skill>.py` to avoid `__pycache__` conflicts with the production script in the cron dir. Clean up temp files after pass.

## clone16 Quality Guards

- **Corporate domains:** added clone16 repo-org domains to `CORPORATE_DOMAINS` (atlas, dubbl, meteroid, mycompany, bitcart, livechat, billionmail, notifuse, mailcoach, pnlcs, slowbooks, taxhacker, ezbookkeeping, gnomeshade, erpclaw, personalaccounter, invio, chattermate, opencom, call-me, endatix, oasis).
- **Bot domains:** added `.bot.com` / `.bot.<tld>` block.
- **Edu/gov TLD exact-match:** fixed `is_edu_gov` for multi-part TLDs like `gob.mx`.
