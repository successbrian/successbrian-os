# Question Format — Gemini Collab

Every question in `pending-questions.md` must follow this 5-part answer shape.
Gemini answers each question in this exact order.

## The 5 Parts

1. **Hard truth** — the brutal fact. No hedging, no "it depends."
2. **Smallest safe action for tomorrow** — what to do Monday morning. One thing, not a roadmap.
3. **What sounds right but is wrong** — the trap. The answer that feels correct but will waste time or cause harm.
4. **Exact verification metric** — the number that proves it worked. Must be measurable, not "things improve."
5. **Owner** — who fixes it. A person or agent name, not "the team."

## Example

**Question:** Why does occupation enrichment pass at 100% but email enrichment is zero?

**Correct answer shape:**
1. Hard truth: msv_queue denies gamma_fleet permission; emails live behind a gate occupations bypass.
2. Smallest safe action: Wire one Harvest pipeline to write harvested emails directly into people.primary_email (bypass msv_queue).
3. What sounds right but is wrong: "Fix msv_queue permissions" — that requires gamma_fleet access we don't have; the queue is a bottleneck, not the root cause.
4. Verification metric: 100 new emails in people.emails with source=harvest within 24h.
5. Owner: enrichment-orchestrator agent.

## Anti-patterns in Questions

- ❌ "What should we do?" — too vague, no answer shape
- ❌ "Should we do X or Y?" — binary, forces Brian to decide without data
- ❌ "Why is X broken?" — asks for diagnosis, not action
- ✅ "What's the single biggest bottleneck and the fastest fix?" — hard truth + action + metric
