# Second-brain review lifecycle (Brian, 2026-09-17)

Supersedes the "re-ask Brian one-at-a-time on 14 days" model for `second_brain` KNOWLEDGE entries
(distinct from `recheck_registry` rules/decisions).

## Decay (ranking, Mem0-style) — researched 2026-09-17

Mem0's "Memory Decay" (docs.mem0.ai/platform/features/memory-decay) is a SOFT RANKING BIAS, never a
filter. Each memory tracks "last retrieved + how often", turned into a 0.3×–1.5× scaling factor
multiplied into the search score:

| State | Factor |
|---|---|
| Just accessed | ~1.5× |
| Touched today | 1.2–1.4× |
| Idle a few days | 0.6–1.0× |
| Idle weeks | 0.4–0.6× |
| Idle months/years | ~0.3× floor (never lower) |

Key facts: never deletes (0.3× is the floor); opt-in per project, off by default, v3 search only;
access history capped at the last 20 touches; pre-decay memories fall back to `event_date` (then
`updated_at`) as a single past touch.

The critical gap: decay is recency/access ONLY — it has no notion of factual correctness. A wrong
fact that keeps getting accessed stays hot (the Morpheus 13B bug was wrong AND hot).

## Our hybrid (decay + review)

- `second_brain` fields added 2026-09-17: `access_count`, `last_accessed_at`, `last_reviewed_at`.
- Decay uses `access_count` + `last_accessed_at` → ranking factor (reorder, never delete).
- Review gate uses `last_reviewed_at` + `last_accessed_at`.

## Review trigger (Brian's rule)

Review an entry when EITHER idle ≥ 45 days OR ≥ 90 days since last review.

## Review mechanism (fleet-driven, report-by-exception)

1. Push to successbrian-os.
2. Routed to the relevant specialist agent by industry/tags.
3. Fresh industry sweep (re-verify relevance + currency).
4. Outcome: refresh (still true) / promote-to-AnythingLLM or expire (stale) /
   ESCALATE to Brian (potential controversy — conflicting sources, material change, needs his call).

Only controversy reaches Brian.

## Data-locality principle (two-box)

Canonical lives where accessed MOST:
- `second_brain` → Altair's box (he accesses it most); Meghan + Lyra query over Tailscale.
- `reference_data` → home box (the fleet accesses it most); Altair holds a replica.
- Inner circle (Altair + Meghan + Lyra) read+write second_brain; other agents are bridge-only.

## Single source of truth for precise values

Model names/sizes, hardware specs → `public.reference_data` (see the `reference-data` skill), NOT
hard-coded in skills. Morpheus = Qwen 2.5 14B — Qwen 2.5 has NO 13B (family is 7B → 14B → 32B).
