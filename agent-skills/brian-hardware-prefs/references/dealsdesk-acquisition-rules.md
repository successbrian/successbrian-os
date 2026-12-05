# DealsDesk hard-coded acquisition rules (Sep 16 2026)

Brian's acquisition preferences are enforced in CODE, not prose. These modules are the
single source of truth — a future session should CALL these functions, not re-derive
the rules from memory.

## /home/dealsdesk/scripts/turnkey_policy.py — form factor + RAM floor

- `is_acceptable(title, harvesting=None)` — turnkey-only when not harvesting
  (rejects barebones + no-SSD). harvesting ON → everything acceptable.
- `is_wanted(title, harvesting=None, min_ram_gb=None)` — full gate:
  form factor + RAM floor (>=24GB default, or a model-specific floor).
- `classify(title)` → kind ∈ {barebones, no-storage, turnkey, storage-only, unknown}
  + has_ram / has_storage / ram_gb fields.
- `extract_ram_gb(title)` — parses "32GB", "2x16GB" (=32), "256GB SSD 32GB RAM" (=32).
- `meets_ram_floor(title, min_gb=None)`, `is_preferred_ram(title)`, `ram_tier(title)`.
- `harvesting_mode()` — reads env `DEALSDESK_HARVESTING` ("1"/"true"/"yes"/"on").
- Constants: MIN_RAM_GB=24, PREFERRED_RAM_GB=32 (env-overridable via DEALSDESK_MIN_RAM /
  DEALSDESK_PREFERRED_RAM).

## /home/dealsdesk/scripts/model_ram_requirements.py — model → system RAM (outside GPU)

For CPU/RAM-first inference of a SPECIFIC model:
- `required_ram_gb(model)` → int or None. Named fleet + Colibri MoE + generic param
  fallback. e.g. shakespeare=48, atlas=96, penny=12, glm-5.2=24, kimi-k3=32.
- `meets_model_ram(model, title)` → bool.
- `MODEL_RAM` dict is the source of truth for those minimums (weight size + KV/OS
  comfort margin — HEURISTICS, adjust as quant/context changes).

## Wiring

`ai_inference_deal_hunter.py` imports `is_wanted` and auto-skips (and counts, as
`minipc_barebones_skipped`) any listing that isn't turnkey + >=24GB RAM.
Backup: `ai_inference_deal_hunter.py.bak-20260916`.

## Usage patterns

- Default sweep: `is_wanted(title)` (turnkey + >=24GB).
- Model-specific hunt: `is_wanted(title, min_ram_gb=required_ram_gb("shakespeare"))`
  or `meets_model_ram("shakespeare", title)`.
- Flip to harvesting: `DEALSDESK_HARVESTING=1` (form factor opens; RAM floor still applies).
