# Crypto Scout — Sep 17 Cycle 2: Key Session Findings

This file points to session-specific data and pitfalls from the Sep 17 crypto scout run that produced 17 new prospects via GitHub clone pipeline when all social platforms were dead.

## Session Data
- **Full results**: `references/crypto-scout-session-sep17b-2026.md` — repo-by-repo yield, pitfall transcripts, platform statuses
- **Prospect IDs**: 290664427–290664537 (people.people + people.emails)

## Critical Pitfalls (not in main SKILL.md)
1. **Name-based person existence check false positive**: `SELECT 1 FROM people.people WHERE first_name=X AND last_name=Y AND source=...` can match a DIFFERENT person with the same name. This caused 48 quality leads to be skipped. **Rule: Never skip based on name lookup alone. Verify EMAIL via `people.emails` (indexed).**
2. **gmail.com is VALID**: Do NOT add entire email providers to BAD_EMAIL_DOMAINS. Only block role patterns (support@, admin@) and generic domains.
3. **DO block psql -c substitution**: `DO $$ ... $$` with `%s` fails via psql -c. Use individual INSERTs or psycopg2 for parameter binding.

## When Social Platforms Are Dead (Reddit 403, Twitter 401, YouTube saturated)
GitHub clone pipeline is the ONLY viable method for crypto developer/investor leads. See `references/crypto-scout-session-sep17b-2026.md` for proven repo targets when core DeFi repos are saturated.
