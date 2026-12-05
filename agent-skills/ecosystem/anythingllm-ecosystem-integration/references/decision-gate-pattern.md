# Decision Gate Pattern - AnythingLLM Governance

This reference documents the decision gate pattern implemented during the Aug 19 2026 session to ensure agent decisions align with Brian's documented wishes in AnythingLLM.

## Core Problem Solved
Agents were making decisions that violated Brian's explicitly documented preferences in AnythingLLM (e.g., proposing GPU-only inference when he documented CPU inference for specific hardware).

## Solution Components

### 1. Keyword-Based Document Retrieval
Instead of relying on broken vector search (lancedb/numpy corruption), uses ripgrep for reliable document discovery:
- Title (filename) matches weighted higher than content matches
- Term frequency scoring in titles for better relevance
- Fallback to content search when insufficient title matches

### 2. Deterministic LLM Judge Prompt
Engineered to reduce non-determinism that caused inconsistent AGREE/DISAGREE judgments:
- Explicit instructions about CURRENT STATE vs FUTURE PLANS
- Guidance to only contradict EXPLICIT statements, not implied preferences  
- Direction to treat EXPLICITLY ASSIGNED ROLES as authoritative current state
- Temperature=0 for maximum determinism
- Required JSON output format with validation

### 3. Robust JSON Parsing
Handles LLM tendency to prefix responses with reasoning text:
```python
text = (resp.get("response") or "").strip()
brace = text.find("{")
if brace > 0:
    text = text[brace:]
m = re.search(r"\{.*\}", text, re.DOTALL)
if not m:
    return {"verdict": "UNKNOWN", "reason": f"unparseable judge output: {text[:200]}"}
```

### 4. Clear Decision Routing
- AGREE: Proceed with decision
- DISAGREE: Escalate to `altair.brian_decisions` table (triggers Brian surfacer)
- UNKNOWN: Flag documentation gap for human review
- Dry-run mode for safe testing

## Implementation Location
See `/home/agents/workspace/scripts/decision_gate.py` for the reference implementation.

## Key Improvements Over Prior Approaches
1. **No broken dependencies**: Works despite lancedb/numpy corruption
2. **Deterministic**: Same input → same judgment (eliminated random AGREE/DISAGREE flipping)
3. **Context-aware**: Understands documented ROLE assignments as current state
4. **Audit trail**: All decisions logged with reasoning and evidence
5. **Escalation path**: Automatic routing of disagreements to Brian's review queue

## Verification Test
```bash
python3 decision_gate.py --topic "Veriton SFF CPU inference" --decision "use CPU for AI inference on Veriton SFF" --dry-run
```
Expected output:
```json
{
  "verdict": "AGREE", 
  "reason": "Fleet doc explicitly assigns Veriton SFF role 'Big-context CPU inference' as current state; future GPU addition (RTX A2000) is planned but not yet implemented",
  "conflict": "",
  "evidence": [...],
  "docs_found": 6,
  "escalated": false
}
```

## Integration Examples
- **Scheduler Consultation**: Schedule orchestrator queries gate before (re)scheduling compute-intensive jobs
- **Hardware Procurement**: Build planner checks gate before recommending hardware for specific roles
- **Model Routing**: Brain delegation architecture consults gate before changing LLM routing decisions
- **Enrichment Pipeline**: Worker selection checked against documented wishes for specialization roles

## Maintenance Guidelines
1. Test retrieval scoring when adding new document types to AnythingLLM
2. Review judge prompt clarity when UNKNOWN rate increases unexpectedly
3. Verify escalation path works by inserting test DISAGREE decisions
4. Monitor for documentation gaps indicated by UNKNOWN verdicts