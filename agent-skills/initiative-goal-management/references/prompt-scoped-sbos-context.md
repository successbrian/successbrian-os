# Prompt-Scoped SBOS Goal Context

## Purpose

When a Hermes `pre_llm_call` hook enriches a prompt from SBOS, retrieve only goals that are relevant to the current user message. Do not inject every active goal or the entire initiative catalog.

## Retrieval Contract

1. Read the current `user_message` and, when useful, the recent `conversation_history` supplied by the hook.
2. Extract a small set of domain terms, entities, agent names, and action verbs from that prompt.
3. Search goal titles/descriptions and linked initiative names for those terms. Prefer graph/initiative relationships when available.
4. Rank exact title/phrase matches above broad keyword matches, then return a small candidate set (normally 5-10 goals).
5. Include only fields needed for reasoning: id, title, short description, priority, status, and initiative relationship.
6. If no goal is relevant, inject no goal list (or a one-line no-match signal). Never fall back to dumping all active goals.
7. Re-evaluate relevance on each turn; do not reuse a session-wide goal list for unrelated prompts.

## Why

The Altair SBOS integration previously fetched all active goals and initiatives once per session. That creates noisy context, increases token cost, can cause unrelated goals to influence decisions, and makes a generic prompt appear to concern the whole SBOS backlog.

## Practical Query Shape

Use a bounded, parameterized query over the relevant goal/initiative fields, for example:

```sql
SELECT g.id, g.title, g.description, g.priority, g.status, i.name AS initiative
FROM public.goals g
LEFT JOIN public.initiatives i ON i.id = g.initiative_id
WHERE g.status = 'active'
  AND (
    g.title ILIKE ANY(ARRAY['%term1%', '%term2%'])
    OR g.description ILIKE ANY(ARRAY['%term1%', '%term2%'])
    OR i.name ILIKE ANY(ARRAY['%term1%', '%term2%'])
  )
ORDER BY
  CASE WHEN g.title ILIKE '%term1%' THEN 0 ELSE 1 END,
  g.priority DESC
LIMIT 10;
```

This is a pattern, not a fixed query: build terms from the prompt, parameterize them safely, and use the actual schema/graph relationships available in the environment.

## Hook Behavior

- `pre_llm_call` should perform a prompt-scoped retrieval, not a one-time session-wide retrieval.
- Keep the injected context short and ephemeral.
- Do not mutate the system prompt or invalidate cached conversation prefixes.
- Treat broad prompts such as “how are our hooks looking?” as infrastructure questions; retrieve only an explicitly relevant integration goal, if one exists.
- Log the query terms and candidate count for verification, but do not log prompt contents containing secrets.

## Verification

Before calling the integration production-ready, confirm with a live or realistic prompt that:

- A specific goal prompt returns the matching goal and initiative.
- A generic prompt does not return the full active-goal backlog.
- Unrelated goals are absent from the injected context.
- The result is bounded and parameterized.
- The hook remains non-blocking if retrieval fails.

## Pitfalls

- Fetching `WHERE status = 'active'` without a relevance filter.
- Caching all goals at `on_session_start` and reusing them for every turn.
- Treating initiative counts as useful prompt context.
- Returning hundreds of goals because a keyword is too generic.
- Injecting full descriptions when a short excerpt is sufficient.
- Using unparameterized SQL built from user text.
