# Kilo Gateway Observations (July 2026)

## Observed Behavior

### Provider Rotation (Free Tier)
**Observed**: 3 provider switches in <2 hours
- DeepSeek V3 → poolside/laguna-m.1:free → Nemotron 3 Ultra 550B → Gemini 2.0 Flash
- Timestamps: ~10:06-10:07 UTC on 2026-07-18
- All 6 agents affected simultaneously (altair, lyra, meghan-gamma, oliabo-lead, meghan-assist-1, meghan-assist-2)

### Error Pattern
```
ERROR: No output from provider
All providers exhausted
```

Appears in all agents' responses in `deliberations/for_gamma.json` — systemic gateway issue, not agent-specific.

### Free Tier Characteristics
- **Model**: `poolside/laguna-m.1:free` (configured in meghan_alpha_kilocode.py:51)
- **Base URL**: `https://api.kilo.ai/api/gateway`
- **No SLA**: Best-effort routing, provider rotation on rate limits/errors
- **Rate limits**: Undocumented, but observed cascading failures across all agents

### Paid Tier (Inferred)
- **Models available**: Nemotron 3 Ultra 550B, DeepSeek V3, Gemini 2.0 Flash
- **Routing**: Likely priority queue, dedicated capacity
- **SLA**: Unknown, but expected higher reliability

## Current Configuration

### meghan_alpha_kilocode.py (CEO Orchestrator)
```python
KILOCODE_BASE_URL = "https://api.kilo.ai/api/gateway"
KILOCODE_MODEL = "poolside/laguna-m.1:free"  # Line 51
```
Uses OpenAI-compatible `/chat/completions` endpoint.

### Credential Storage
`/home/successbrian/.hermes/profiles/dealdsk/auth.json`:
```json
{
  "credential_pool": {
    "kilocode": [{
      "id": "dcbd71",
      "label": "KILOCODE_API_KEY",
      "auth_type": "api_key",
      "source": "env:KILOCODE_API_KEY",
      "base_url": "https://api.kilo.ai/api/gateway"
    }]
  }
}
```
- Single API key shared across all agents
- No per-tier or per-agent key separation
- Secret stored in environment, auth.json only has fingerprint

## Agent Fleet Model Needs (9 Agents)

| Agent | Role | Criticality | Recommended Tier |
|-------|------|-------------|------------------|
| altair | VP Infra / Chief Opportunity Scout | Critical | Tier A (Paid) |
| meghan-gamma | CEO Orchestrator | Critical | Tier A (Paid) |
| dealsdesk | Marketplace / Grading Engine | Critical | Tier A (Paid) |
| oliabo-lead | Lead Scouting | Batch | Tier B (Free) |
| real-estate-lead | Real Estate Lead Gen | Batch | Tier B (Free) |
| lyra | Training / Fine-tuning | Batch | Tier B (Free) |
| meghan-assist-1 | CEO Assistant | Batch | Tier B (Free) |
| meghan-assist-2 | CEO Assistant | Batch | Tier B (Free) |
| blog-specialist | Content/SEO (offline) | Batch | Tier B (Free) |

## Implications

1. **Free tier unsuitable for critical agents** — Observed instability affects all agents simultaneously
2. **Need paid routing for Tier A** — At minimum altair, meghan-gamma, dealsdesk
3. **Credential separation needed** — Different keys for paid vs free tier
4. **Token accounting missing** — No `token_accounting.py` found in filesystem
5. **Fallback chain required** — Local vLLM fallback for when gateway fails entirely

## Recommended Actions

1. [ ] Provision Kilo Gateway paid tier for Tier A agents
2. [ ] Create separate API keys: `KILOCODE_API_KEY_PAID`, `KILOCODE_API_KEY_FREE`
3. [ ] Implement `model_routing.yaml` with per-agent tier assignment
4. [ ] Build `token_accounting.py` with PostgreSQL backend
5. [ ] Add local vLLM fallback (Gemma 4 12B 4-bit) for complete gateway outage
6. [ ] Monitor provider switches — alert on >2/hour