# Gate-Based Priority — Research Findings (Sep 2026)

Brian's principle: priority is DERIVED from named gates (revenue gate, space gate,
compliance gate), not hand-set as a high/medium/low label. A daily review promotes
items whose gates opened. This file is the condensed research on what already exists
so we don't rebuild it, and the exact formula to adopt.

## The formula (verified from primary sources)

- **Cost of Delay (CoD)** — Don Reinertsen. "The partial derivative of total expected
  value with respect to time." The money/outcome lost per unit of delay. Units $/time.
- **CD3 = Cost of Delay Divided by Duration** — Reinertsen's ranking: work highest
  CoD÷Duration first.
- **WSJF = CoD ÷ Job Size** — SAFe's operationalization. Four inputs:
  `CoD = User/Business Value + Time Criticality + Risk Reduction/Opportunity Enablement`.
  Priority score = CoD ÷ effort.

Maps to Brian's gates: the "gates" (revenue gate, space gate, compliance gate) are the
CONCRETE CAUSES of delay — more actionable for a solo operator than an abstract $/time
number. Compute: priority = (leverage of the item) ÷ (effort), gated by open/closed
state on each named gate.

## Existing tools that compute readiness from a dependency graph

| Tool | URL | Why it matches |
|---|---|---|
| Beads (`br`) | github.com/Dicklesworthstone/beads_rust | `br ready` = unblocked set; `br scheduler` ranks ready work with explainable evidence |
| Beads Viewer (1680★) | github.com/Dicklesworthstone/beads_viewer | PageRank + critical path over a dependency DAG; `--robot-next` top pick |
| Plandeck | github.com/OthmanAdi/plandeck | dependencies unlock into *Ready*; Ready is COMPUTED, not hand-set |
| Taskwarrior | taskwarrior.org | `urgency` polynomial: `blocking +8.0`, `blocked −5.0`, `waiting −3.0` — blockers genuinely move priority |
| WSJF plugins | Microsoft Azure DevOps / cfpb/jira / Trello power-up | auto-calc priority = CoD ÷ size (inputs hand-scored, not gate state) |

**Headline: Beads and Plandeck both model work as a DAG (graph), not a tree.** This is
the same shape as Brian's "activities are multi-purpose nodes" realization. No
mainstream tool (Jira, Linear, Trello) does priority-from-gates; the DAG-based niche
tools are the closest. A thin custom layer = WSJF formula + DAG readiness, tuned to
Brian's named gates and multi-purpose activity nodes.

## Non-enterprise gate tools (mostly absent)

- Stage-Gate (Cooper) = trademarked NPD phase-gate process; software is all enterprise
  (Wellspring/Sopheon Accolade, Planisware, Planview). No solo implementation.
- Theory of Constraints (Goldratt) drum-buffer-rope = bottleneck sequencing; tooling is
  enterprise (Exepron, TameFlow). No solo tool.

## Verdict for Brian

Formula exists (WSJF/CoD). Graph mechanic exists (Beads/Plandeck DAG). The combination
— named gates + multi-purpose activity nodes + daily "which gates opened" review — does
NOT exist turnkey. Build a thin custom layer; don't buy enterprise Stage-Gate/ToC tooling.

## Source notes

web_search backend returned garbage this session; findings verified via GitHub REST API,
Wikipedia, SAFe, and Reinertsen's site directly. Linear/Height verdicts are lower-confidence
(SPA docs unreachable) — treat those as unverified.
