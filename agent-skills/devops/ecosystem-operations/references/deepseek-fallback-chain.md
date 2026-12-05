# DeepSeek Fallback Chain — Authorized Free Models

**Established:** Sep 12, 2026 (Brian directive)
**Updated:** Sep 12, 2026

## Rule

DeepSeek API balance negative/zero is EXPECTED operational state — NEVER log as issue.

## Fallback Chain (always available)

**NO kilo-auto/free, NO ollama** (Brian directives).

1. `nvidia/nemotron-3-ultra-550b-a55b:free` — Primary via kilocode gateway
2. `nvidia/nemotron-3-super-120b-a12b:free` — Secondary via kilocode
3. `stepfun/step-3.7-flash:free` — Tertiary via kilocode
4. `inclusionai/ling-3.0-flash-vl:free` — Quaternary via kilocode

All DeepSeek-dependent agents MUST override to these at runtime. This is standard operational pattern.

## Agents Using This Chain

- `oliabo-drjerry-zoom` — DrJerryZoom campaign
- `oliabo-followup` — Key closing agent
- `vera` — Enrichment service
- `enrichment-people` — People enrichment specialist (defaults to nemotron-3-ultra:free)

## Config Pattern

```yaml
fallback_providers:
- provider: kilocode
  model: nvidia/nemotron-3-ultra-550b-a55b:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: nvidia/nemotron-3-super-120b-a12b:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: stepfun/step-3.7-flash:free
  base_url: https://kilo.ai/api/gateway
- provider: kilocode
  model: inclusionai/ling-3.0-flash-vl:free
  base_url: https://kilo.ai/api/gateway
```

## Verification

```bash
grep -r "kilo-auto/free\|ollama" ~/.hermes/profiles/*/config.yaml && echo "FAIL: forbidden patterns found"
```