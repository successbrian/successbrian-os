# Proposal workflow — multiple ideas, one-by-one sign-off

When Brian asks for a batch of improvement ideas he signs off on ONE BY ONE
("research + propose only, do NOT build"), follow this shape. Verified 2026-09-15.

## Write each idea as its own ledger row

- EACH idea = one `brian_share.py` row — never one blob. That is what lets
  `brian_ack.py <id>` sign each off independently.
- One line per idea: WHAT the idea is + WHY it matters (value) + rough effort
  (S/M/L). Keep under ~2 sentences.
- `--source <agent>-research`; `--importance critical|high|normal` with `critical`
  reserved for the 1-2 highest-impact, `high` for the rest of the top tier.

Example:
```
python3 /home/successbrian/scripts/brian_share.py \
  "Activate ONE revenue stream to first dollar in 14d (all 15+ streams $0 today). Effort: M" \
  --source altair-research --importance critical
```
→ prints `recorded insight #N (status=unshared)`; parse the id from that line.

## One summary note to scratchpad

After writing all entries, write ONE summary to `altair.scratchpad` with
`category='research-ideas'`, listing the idea→id map (grouped by importance) so the
sign-off digest can reference ids. Insert via psycopg2 with parameters — `psql -c`
does NOT support `%s` placeholders (see `postgres-operational-patterns`).

## Boundaries

- Do NOT create goals/initiatives or build anything — proposal only until Brian acks
  each id via `brian_ack.py <id>`.
- Do NOT touch any table/row other than `brian_learnings` + `scratchpad`.
- Avoid duplicating already-unshared learnings: `brian_ack.py list` first, then propose
  only genuinely new ideas.
