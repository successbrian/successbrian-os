# Gate-Based Priority (priority derived from blockers, not hand-set)

Brian's principle (2026-09-12): priority is NOT a label; it's DERIVED from named gates.
A thing can be real but "on hold" because it's blocked by gates (revenue gate, space gate,
compliance gate). Daily review = "which gates just opened?" → promote items behind them.

## The established formula (verified from primary sources)

**WSJF (Weighted Shortest Job First)** — from SAFe:
```
WSJF = Cost of Delay ÷ Duration
Cost of Delay = Business Value + Time Criticality + Risk Reduction/Opportunity Enablement
```

**Cost of Delay (Reinertsen)** — the partial derivative of total expected value with
respect to time. "What would it cost us if this were delayed by 1 month?" ~85% of PMs
don't know their own CoD; intuition is off by 50:1, so quantify it.

**CD3** = Cost of Delay Divided by Duration (same as WSJF).

## Readiness ladder

**Technology Readiness Level (NASA, TRL 1-9)** — TRL 1 = basic principles → TRL 9 =
proven in operation. Gate-based *readiness* (not priority), but the "readiness ladder"
mechanic maps to Brian's gates: a thing can't be "ready" until it clears a level.

## Existing tooling that ALREADY derives priority from gates

No mainstream tool does it, but small open-source ones do — and they're all DAG/graph
based, which confirms graph-not-tree:

- **Beads (`br`)** — github.com/Dicklesworthstone/beads_rust — `br ready` = the unblocked
  set; `br scheduler` ranks ready work with explainable evidence.
- **Beads Viewer** (~1680★) — PageRank + critical path over a dependency DAG; priority is
  computed from the graph.
- **Plandeck** — github.com/OthmanAdi/plandeck — dependencies unlock into *Ready*; Ready
  is computed, not hand-set. Critical path lights up.
- **Taskwarrior** — `urgency` is a polynomial with `blocking +8.0`, `blocked −5.0`,
  `waiting −3.0`. Blockers genuinely MOVE the priority number.
- **WSJF plugins** (Azure DevOps, cfpb/jira, Trello power-up) — auto-calc priority =
  CoD ÷ size, but inputs are hand-scored, not gate state.

## What to build for SBOS (thin layer, formula already solved)

- Gates are NAMED things (revenue gate, space gate, compliance gate) — model as `gate` nodes.
- A node is `blocked_by → gate` (edge type).
- A node's readiness = are all its `blocked_by` gates open?
- A node's priority = WSJF-ish = (value of its `monetizes`/`feeds` edges) ÷ (open gates).
- Daily scan recomputes from gate state, not hand-set priority.

## Stage-Gate (Cooper) — for completeness, NOT a fit

Stage-Gate = projects move through Stages separated by go/kill Gates. Enterprise-only
software (Sopheon Accolade/Wellspring, Planisware, Planview). No solo/non-enterprise
implementation exists. Closest lightweight analog = idea funnels (Viima, HYPE, Aha!).

## Theory of Constraints (Goldratt)

Drum-Buffer-Rope / bottleneck focus. Find the constraint, sequence everything around it.
Enterprise tools (Exepron, TameFlow) implement CCPM but none for solo use. Useful concept
for Brian: identify the ONE gate that blocks everything, clear it first.
