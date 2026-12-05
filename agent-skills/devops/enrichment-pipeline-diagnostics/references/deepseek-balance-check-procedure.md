# DeepSeek Balance Check Procedure

**Last verified**: Sep 22 2026 (cron session — balance confirmed NEGATIVE/UNAVAILABLE, fleet confirmed on free KiloCode, deepseek_balance_monitor.py confirmed EXISTS at /home/dealsdesk/scripts/)

## Why this matters
DeepSeek key `sk-276...ed97` is DEAD (401 AUTH INVALID since Sep 8 2026). Fleet runs exclusively on free KiloCode models. Balance checks confirm no accidental re-enablement.

## Step-by-step check

### 1. Check live balance (correct table)

**WRONG**: `ecosystem_central.deepseek_accounts` — does NOT exist
**CORRECT**: `llm_trainer.altair.deepseek_balance_history` on `llm_trainer` database

```bash
ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 100.118.53.47 \
  "PGPASSWORD='Succe55Brian!2026' psql -h 100.118.53.47 -U successbrian -d llm_trainer -c \"SELECT checked_at, is_available, total_balance, granted_balance, topped_up_balance, status, api_key_prefix FROM altair.deepseek_balance_history ORDER BY checked_at DESC LIMIT 5;\""
```

> ⚠️ SSH to Alpha takes 6-10s — ConnectTimeout=15 required (see SKILL.md pitfall). Default 5-10s will time out.

Column is `checked_at` — NOT `updated_at`.

### 2. Run balance monitor script

```bash
python3 /home/dealsdesk/scripts/deepseek_balance_monitor.py [--health]
```

Output: "ALL HEALTHY" = no DeepSeek API keys found across fleet. Checks for API keys in env configs, NOT balance directly.

### 3. Verify fallback catalog (authoritative)

```bash
cat ~/.hermes/shared/llm_fallback_catalog.json | python3 -c "import sys,json; d=json.load(sys.stdin); print('Primary:', d['primary']['provider'], '/', d['primary']['default']); print('DeepSeek available:', d['deepseek']['available'], '-', d['deepseek']['reason']); print('Models:', len(d['kilocode']['free_models']), 'in chain,', len(d['fallback_chain']), 'in chain')"
```

Confirms: primary=kilo-auto/free, deepseek.available=false, 12 free KiloCode models.

### 4. Verify all profiles on free tier

```bash
cd ~/.hermes/profiles && for d in */; do cfg="${d}config.yaml"; if [ -f "$cfg" ]; then echo "$(basename $d): $(grep -E '^  default:' "$cfg" 2>/dev/null | head -1 | awk '{print $2}')"; fi; done
```

Confirm ALL profiles show `kilo-auto/free`. Zero DeepSeek primary configs expected.

### 5. Check for stale DB entries

```bash
PGPASSWORD='Succe55Brian!2026' psql -h 100.118.53.47 -U successbrian -d llm_trainer -c "SELECT agent_name, provider, model, priority FROM altair.agent_fallback_providers WHERE provider ILIKE '%deepseek%' ORDER BY agent_name;"
```

⚠️ This table CAN be stale after DeepSeek deprovisioning. As of Sep 18: 9 agents show DeepSeek priority-1 despite all profiles on free tier. **The catalog is authoritative; the DB is not auto-synced.** Flag stale entries for manual cleanup.

## Script locations

| Script | Location | Purpose |
|--------|----------|---------|
| `deepseek_balance_monitor.py` | `/home/dealsdesk/scripts/` | Checks fleet for DeepSeek API keys, reports health |
| `free_fallback_refresh.py` | `/home/successbrian/scripts/` | ONE source of truth for fallback chain; fetches Kilo catalog, filters models, rewrites profiles |

## Fallback chain order (Brian standing order)
DeepSeek (primary) → Groq free → Kilo Code free (best-first). When DeepSeek unavailable, `free_fallback_refresh.py` flips to Kilo Code primary.

## Key facts (Sep 22 2026)
- DeepSeek balance: NEGATIVE/UNAVAILABLE (last numeric: -$0.35 Sep 5, status=error Sep 8)
- Direct API curl: HTTP 401 confirmed Sep 22
- All local profiles: kilo-auto/free (31 verified Sep 22; "44" in docs refers to Alpha fleet)
- Catalog: deepseek.available=false, 12 models in chain
- Stale DB: 9 agents in agent_fallback_providers still show DeepSeek priority-1 (catalog authoritative)
- **deepseek_balance_monitor.py EXISTS** at /home/dealsdesk/scripts/ (14673 bytes). Prior entries (Sep 18-19) incorrectly reported NOT FOUND. Always verify file existence.
- DeepSeek key sk-276...ed97 is DEAD (401 since Sep 8). New key required for re-enablement.
