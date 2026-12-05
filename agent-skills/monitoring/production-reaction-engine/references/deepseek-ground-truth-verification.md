# DeepSeek Ground-Truth Verification Pattern

**Date confirmed**: Sep 16 2026

## The Problem
DeepSeek availability claims can conflict with local configuration.
- SOUL.md / memory may report "balance verified available" (from API check at different config or stale data)
- `check-deepseek-balance.sh` may return `KEY_NOT_FOUND` / `DEEPSEEK_STATUS=DEPROVISIONED`
- These are NOT contradictory if no local profile actually has a configured key

## Ground-Truth Pattern
When DeepSeek status is ambiguous, grep ALL profile .env files:
```bash
grep -q DEEPSEEK_API_KEY /home/successbrian/.hermes/profiles/altair/.env 2>/dev/null && echo "HAS_KEY" || echo "NO_KEY"
grep -q DEEPSEEK_API_KEY /home/successbrian/.hermes/profiles/real-estate-lead/.env 2>/dev/null && echo "HAS_KEY" || echo "NO_KEY"
```

**If NO profile has `DEEPSEEK_API_KEY`**: DeepSeek is DEPROVISIONED regardless of:
- API balance check results (API returns 401/KEY_NOT_FOUND when no key is configured)
- SOUL.md or memory notes about "available" balance (may reference different config or stale data)
- `check-deepseek-balance.sh` output (reads real-estate-lead .env specifically, may not reflect altair state)

## Decision Rule
Local .env grep is the authoritative check for DEPROVISIONED state. API balance checks and SOUL.md notes are secondary and may drift. When in doubt: no key in .env = DEPROVISIONED = hard stop for all DeepSeek-funded enrichment.
