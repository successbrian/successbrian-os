# Rank Infrascructure Flag Behavior

The `--all-pending` flag in `rank_infra.py` does **not** select listings with status = 'pending'. Instead, it selects listings where:

- `scraped_via = 'infra_sourcing'`
- `status = 'active'`

The term "pending" in the flag name is a historical misnomer; it refers to infra_sourcing listings that are active and awaiting ranking.

The script orders results by `deal_tier DESC, discount_pct DESC NULLS LAST`.

Output includes a score breakdown and saves rankings to the `infra_rankings` table in `ecosystem_central`.

See also: `references/infra-ranker-persistence.md` for schema details.