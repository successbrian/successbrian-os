# Deliberation Output Format Reference

## Template for Multi-Agent Deliberation Output

Each agent provides three sections:
- **POSITION**: Bold stance with confidence rating (HIGH/MEDIUM-HIGH/MEDIUM/LOW)
- **EVIDENCE**: Key facts, live data points, hardware state, prior art
- **CONFIDENCE**: Explicit rating with qualification
- **VERIFICATION_NEEDED**: What specialist should verify (DealsDesk / Oliabo / Meghan / Lyra / None)

## Cross-Agent Summary Table

| Agent | Position | Confidence | Key Bottleneck |
|-------|----------|------------|----------------|
| Altair | ... | HIGH | ... |
| DealsDesk | ... | HIGH | ... |
| Meghan-Gamma | ... | HIGH | ... |
| Meghan-Assist-1 | ... | MEDIUM-HIGH | ... |
| Meghan-Assist-2 | ... | HIGH | ... |
| Oliabo-Lead | ... | MEDIUM | ... |

## Consensus & Disagreements Section

- **CONSENSUS**: What all agents agree on
- **DISAGREEMENT**: Where agents diverge and resolution path
- **VERIFICATION CHECKLIST**: Action items for next deliberation

## Single-Agent JSON Output Format (Task-Specific)

For focused single-agent deliberations (e.g., Altair on infrastructure tasks), the requester may specify a JSON format:

```json
{
  "position": "Stance summary with key reasoning",
  "confidence": "XX%",
  "bottleneck": "Primary constraint or limiting factor",
  "evidence": "Numbered or bulleted facts, live data, hardware state",
  "recommendation": "Specific actionable next steps"
}
```

**Fields:**
- `position`: Concise stance (1-2 sentences)
- `confidence`: Percentage with % sign
- `bottleneck`: The limiting factor (hardware, budget, data, personnel)
- `evidence`: Concrete facts with sources (files, live queries, web search)
- `recommendation`: Specific next steps, not vague suggestions

## Live Data Injection Pattern

Reference live metrics directly in evidence:
- `11 cash buyers found (Phase 2, 10hrs)`
- `25/25 NULL prices resolved`
- `Buy Score = eBay Median Sold / Asking × Condition × Liquidity`
- `eBay Browse API production key ACTIVE`
- Hardware: `K11-Alpha (AMD Ryzen 9 8945HS, 92GB RAM, 40GB available, 16 threads)`

## Example Usage

See `task_008_deliberation.md` in deliberations/ for a complete example from 2026-W29 Task 8: Deal Flow Improvement.