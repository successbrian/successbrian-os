# Indian Name Parsing Pitfall (Sep 18 2026)

## Problem
Commit authors with 3+ name tokens from South Asian contributors follow first+middle+surname pattern where the LAST token is the surname, NOT the middle.

## Example
- Git author name: "Neeraj Kumar Jha"
- **Wrong**: first="Neeraj", last="Kumar" (middle name treated as surname)
- **Correct**: first="Neeraj", last="Jha" (last token is surname)
- Pattern: "Rahul Narendra Modi" → first="Rahul" last="Modi"

## Fix
In name parsing logic, for 3+ token names: first=token[0], last=last token, ignore middle tokens. Verify via `/users/{login}` profile bio before inserting.

## Verification
- Post-insert correction required on Sep 18 2026: person ID 290713793, last_name fixed from "Kumar" to "Jha"
- Source: ai-scout cycle, PyTorch contributor commit history

## Related
- See `github-commit-email-extraction` SKILL.md Step 3 Name Parsing Fixes (updated Sep 18 2026)
