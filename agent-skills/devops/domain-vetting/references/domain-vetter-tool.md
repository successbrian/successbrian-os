# domain_vetter.py — Location & Usage

The domain vetting CLI tool lives at:
  /home/successbrian/domain_vetter.py

Database: altair.public.domain_ideas (on localhost via Unix socket as successbrian)

## Key Design Decisions

1. **JSON aggregation for pg_rows()** — multi-line text fields (pros, cons, discussion) would break pipe-delimited parsing. The tool uses `json_agg(row_to_json(t))` to handle newlines properly. See database-consolidation skill for the pattern.

2. **No algorithmic scoring** — Brian explicitly rejected auto-scoring for domain selection. Removed the 4-component weighted engine (SEO 35%, Brand 25%, Monetize 25%, Content 15%) and replaced with simple high/medium/low priority set by Brian.

3. **Timestamped discussion threads** — every pro, con, and discussion note gets a `[YYYY-MM-DD HH:MM]` timestamp so the conversation history is auditable.

4. **Status pipeline** — new → discussing → researching → shortlisted → approved/rejected → acquired → live. The `discuss` command auto-promotes from 'new' to 'discussing'. `research` sets 'researching'. `decide` handles the rest.

5. **`next` command** — shows domains sorted by priority (high→medium→low), then by freshness (undiscussed first). This is the go-to command when Brian says "what should we talk about?"
