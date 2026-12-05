# SBOS ↔ Keyword Research ↔ Blog Idea Bridge

Session reference: 2026-09-20

## Canonical ownership and identity

| Layer | Canonical records | Ownership |
|---|---|---|
| Content identity | `public.blog_ideas` | blog_manager / content engine |
| Keyword and article planning | `public.blog_keywords`, `public.blog_content_plan` | blog_manager / content engine |
| Shared keyword research | `public.keyword_inventory` | shared infrastructure |
| Orchestration state | `successbrian_os.blog_state`, `priority_actions` | SBOS |
| Publish/skip handoff | `successbrian_os.content_decisions` | SBOS |

Do not infer that `successbrian_os.blog_state.blog_id` references `public.blog_ideas.id`. In the verified dataset, `blog_state` had 76 architecture/planning-goal rows while `blog_ideas` had six real blog records. Their ID domains did not overlap (`blog_state.blog_id` included values such as 26, 68, and 98; `blog_ideas.id` was 1–6). Treat `blog_state` as orchestration metadata and `blog_ideas` as the canonical content identity.

## Verified integration pattern

1. Link `keyword_inventory.blog_id` only through an explicit, verified relationship to `blog_ideas.id`.
2. Do not treat substring similarity or title-case differences as a safe automatic bridge. A zero exact-phrase result is a namespace/format warning, not evidence that linking succeeded.
3. Expose agent-facing summaries through views such as:
   - `successbrian_os.blog_idea_keyword_summary` — one row per canonical blog idea, with inventory, winning, high-opportunity, and draft counts.
   - `successbrian_os.blog_keyword_dashboard` — keyword-level detail for linked inventory records.
4. Store SBOS publish/skip or priority decisions in `successbrian_os.content_decisions`; keep article generation in blog_manager.
5. Have the ideation engine read pending SBOS candidates, use them as prioritized inputs, and mark `action_taken` only after the corresponding content-plan record is actually created.
6. Deduplicate across `blog_keywords`, `blog_content_plan`, and `keyword_inventory` using normalized phrase + blog ID + intent, plus slug uniqueness.

## Safe sync behavior

- Inspect live schemas before creating views or writing SQL; never assume columns such as `search_volume`, `intent_category`, or `blog_idea_id` exist.
- Use idempotent `INSERT ... ON CONFLICT`, targeted updates, and transactions.
- Avoid delete-first synchronization. A failure after `DELETE` can erase the dashboard.
- Make every run produce a compact delta report: blogs inspected, candidates found, rows inserted/updated, duplicates skipped, and errors.
- Verify the view executes and returns the expected canonical-blog count after deployment.

## Safe script-edit pattern

A fragile whole-file rewrite using substring/line slicing removed the header and helper functions from `blog_ideation.py` during this session. Use this sequence instead:

1. Copy the original to a recoverable backup before editing.
2. Patch the smallest exact function/block, preferably with an AST-aware or structured patch tool.
3. Run `ast.parse()` or `python -m py_compile` before execution.
4. Run a dry run that cannot mutate production data.
5. Run one real cycle and capture stdout/stderr plus exit code.
6. Query database deltas by timestamp, ID range, or immutable run ID; do not infer success from script output alone.
7. Run the cycle a second time to prove idempotency.

## Verified session metrics

- Canonical blogs: 6.
- `keyword_inventory` rows linked to a blog: 11 of 15,145.
- Exact `keyword_inventory.phrase` ↔ `blog_keywords.keyword_phrase` overlap: 0.
- `blog_state.blog_idea_id`: 0 of 76; intentionally left unresolved because the tables are different entity systems.
- `content_decisions`: one pending high-value candidate for Wellness Review Hub, score 95.
- `blog_ideation.py` completed successfully, surfaced the SBOS candidate, and generated four ideas on the first run; the second run generated zero because existing keywords/slugs were deduplicated.

## Verification queries

```sql
SELECT bi.id, bi.name,
       COUNT(DISTINCT bk.id) AS blog_keywords,
       COUNT(DISTINCT ki.id) AS inventory_keywords,
       COUNT(DISTINCT ki.id) FILTER (WHERE ki.status = 'winning') AS winning
FROM public.blog_ideas bi
LEFT JOIN public.blog_keywords bk ON bk.blog_id = bi.id
LEFT JOIN public.keyword_inventory ki ON ki.blog_id = bi.id
GROUP BY bi.id, bi.name
ORDER BY bi.id;

SELECT COUNT(*)
FROM successbrian_os.blog_idea_keyword_summary;

SELECT COUNT(*)
FROM successbrian_os.content_decisions
WHERE action_taken = FALSE;
```
