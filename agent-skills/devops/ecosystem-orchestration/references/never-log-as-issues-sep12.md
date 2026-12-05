# Never-Log-As-Issues Rules (Sep 12, 2026 — Brian Direct Correction)

The following are **EXPECTED operational states** and must NEVER be logged as issues in altair.issues or any tracking system:

| Pattern | Why It's Not an Issue | Standard Workaround |
|---------|----------------------|---------------------|
| **DeepSeek API balance negative/zero** | Standard fallback chain always exists | Free model chain: `nvidia/nemotron-3-ultra-550b-a55b:free` → `nvidia/nemotron-3-super-120b-a12b:free` → `stepfun/step-3.7-flash:free` → `inclusionai/ling-3.0-flash-vl:free` (NO kilo-auto/free, NO ollama until Brian says) |
| Any provider with configured free model fallbacks | Expected ops — all agents override at runtime | Runtime model override to free models |
| Load spike from stuck EXPLAIN ANALYZE queries (16h+) | Known infrastructure pattern, not a bug | PgBouncer enforcement + query timeout killers (TKT-001) |

**Rule:** If a workaround is documented and standard, it's NOT an issue — it's ops. Logging it creates noise.

---

## Free Model Fallback Chain (Canonical, Sep 12 2026)

**NEVER use:**
- `kilo-auto/free` — FORBIDDEN
- `ollama` — FORBIDDEN (until Brian says otherwise)

**ALWAYS use (in order):**
1. `nvidia/nemotron-3-ultra-550b-a55b:free` (primary — 1M context, LOCAL ONLY, no key)
2. `nvidia/nemotron-3-super-120b-a12b:free` (secondary — 128K context)
3. `stepfun/step-3.7-flash:free` (tertiary)
4. `inclusionai/ling-3.0-flash-vl:free` (quaternary)

All DeepSeek-dependent agents (drjerry-zoom, followup, vera, enrichment-people) MUST override to free models at runtime. This is standard operational pattern.