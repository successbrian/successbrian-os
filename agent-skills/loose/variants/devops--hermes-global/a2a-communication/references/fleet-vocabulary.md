# Fleet Vocabulary — Precision in Agent Identity & Operations

This reference captures Brian's language conventions for describing agent identity,
fleet operations, and ecosystem structure. These are NOT optional style preferences —
they convey specific operational semantics.

## "Moved" vs "Mirrored"

| Say | Don't Say | When |
|-----|-----------|------|
| "Meghan established Altair in the fleet hierarchy" | "Altair was mirrored" | Meghan created identity docs (AGENT.md, IDENTITY.md) for an agent in `agents/<name>/` |
| "Altair was moved into the org chart" | "Altair was mirrored" | Same — the agent gained official identity docs |
| "The script was mirrored/copied" | "The agent was mirrored" | Only use "mirror" for file copies, never for agent identity |

**Rule of thumb:** Agents are established, moved, relocated, or documented — never mirrored.
Files can be mirrored (copied). Identities cannot.

## SuccessBrian OS (SBOS) Structure

```
SBOS (internal "Paperclip" workflow/automation layer)
└── Meghan Alpha — CEO of SBOS
    ├── Revenue Pipeline: MLM
    │   ├── Oliabo Edina — campaign (Edina, MN events)
    │   └── Vera — lead enricher (fragments → full profiles)
    ├── Revenue Pipeline: Deal Desk (PC flips)
    └── Other pipelines...
    ├── Lyra — SBOS workflow organizer (non-MLM, platform-level)
    └── Altair — main assistant / A2A bridge
```

Key points:
- **Meghan is CEO** of SBOS, not just "Council Chair"
- **Pipelines** are the revenue streams inside SBOS. MLM is one of several.
- **Vera** is the MLM pipeline's enricher — converts scout fragments to full profiles
- **Lyra** is an SBOS-level workflow organizer, separate from MLM
- **Altair** is main assistant + A2A bridge, not tied to any one pipeline

## Agent Role Descriptions

| Agent | Role Description | Precision Rules |
|-------|-----------------|-----------------|
| Meghan Alpha | CEO of SuccessBrian OS | Not just "Council Chair" or "orchestrator" — CEO of the OS |
| Lyra | Workflow organizer (SBOS-level) | NOT part of MLM pipeline (Brian corrected this confusion) |
| Vera | Lead enricher (MLM pipeline) | Receives from intel scouts, outputs enriched profiles |
| Oliabo Edina | MLM campaign (Edina, MN) | Event-based: June 11 + biweekly after |

## Naming Conventions

- **SuccessBrian OS** — full name. Abbreviation: **SBOS** (acceptable in compact context)
- **"Paperclip"** — descriptive analogy for what SBOS is, not its name
- **"Meghan Alpha"** — two-word name, not "Meghan" alone in operational context
- Agent names are lowercase on the A2A hub (e.g., "altair", "meghan-alpha", "edina-prospector")
- Pipeline names are descriptive: "MLM pipeline", "deal desk pipeline"
