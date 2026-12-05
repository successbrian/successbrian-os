# Crypto Scout Session — Sep 19 2026 (v2)

## Context
GitHub API rate limit FRESH (60/60). Reddit ❌ 403, Twitter ❌ 401, YouTube ❌ dead. Brian explicitly requested Reddit/Twitter/YouTube check — all confirmed DEAD per skill protocol. GitHub commit email extraction is the ONLY working channel.

## Pipeline
8 repos cloned (1 full-contributor sweep + 7 depth-50):
- smartcontractkit/chainlink (proven high-yield)
- 0xSequence/sequence.js (full-contributor `--filter=blob:none --no-checkout`)
- ethereum/EIPs
- gemwalletcom/wallet
- 0xcregis/anychain
- dwallet-labs/ika
- emeraldpay/dshackle
- Decurity/semgrep-smart-contracts

## Results
- Raw contacts: 3,729
- Unique emails: 129
- Net-new (not in DB): 87
- Quality leads inserted: **13** (IDs 290759319–290759331)

| Name | Email | Repo |
|------|-------|------|
| Michael Standen | mstan@horizon.io | chainlink |
| Matt Rintoul | matt@matt416.com | sequence.js |
| William Hua | william@attente.ca | chainlink |
| Patryk Kalinowski | pkal@horizon.io | sequence.js |
| Patryk Kalinowski | patryk@kalinowski.dev | sequence.js |
| Vojtech Vitek | vv@horizon.io | sequence.js |
| Marcin Gorzynski | marcin@gorzynski.me | chainlink |
| Agustin Aguilar | agusgit@pm.me | sequence.js |
| Lorenzo Fontoura | lorenzo@nioel.com | chainlink |
| Nicolas Mahe | nicolas@mahe.me | chainlink |
| Esaul Parra Garcia | epg323@ucla.edu | chainlink |
| Pawel Bylica | pawel@hepcolgum.band | sequence.js |
| Igor Artamonov | igor@artamonov.ru | chainlink |

## Key Filtering Lessons
1. **Name validation regex `^[a-z0-9]{6,}$` rejects real names:** "Michael" matches this pattern because git configs store first names in lowercase. Fix: only reject CLEARLY handle-like patterns (digits+lowercase, very long lowercase strings, ALL-CAPS usernames).
2. **Git author name vs email local-part:** Git author field is often title-case real name ("Michael Standen") while email local-part is a handle ("mstan@horizon.io"). Trust git author name as primary; email local-part as fallback.
3. **Single-token git author names:** When git author name is a single word AND email local-part has no `.` or `_` separator, the name comes from the git author field. Don't reject just because it's a single word — check if it's title-case (real name) vs all-lowercase (handle).
4. **Hotmail rejection:** Per AI scout skill, reject hotmail.com but accept gmail.com, outlook.com, proton.me, pm.me, hey.com as personal domains.
5. **Personal domains yield quality leads:** `@pm.me`, `@gorzynski.me`, `@nioel.com`, `@matt416.com`, `@horizon.io` all produced valid leads. Don't over-filter non-gmail personal domains.

## DB Impact
- people.people: 3,482 → 3,496 (+14: 13 new + 1 pre-existing enriched)
- people.emails: 3,473 → 3,487 (+14)

## Scripts
See `scripts/name_validator.py` for the corrected name validation logic.
