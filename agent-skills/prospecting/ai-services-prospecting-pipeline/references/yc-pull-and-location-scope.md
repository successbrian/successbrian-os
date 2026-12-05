# Prospecting location scope + YC pull result (Sep 2026)

## Location is NOT a hard requirement (user correction — read first)

Brian corrected an over-constraint when pulling prospects:

> "usa only is NOT a requirement for this pull, i'm not sure I said that it was, ever."

Lesson: for AI-services prospecting (and prospect pulls generally), the ICP is defined by
**team size / funding / hiring status — NOT location.** Location is a soft *preference*
(Twin Cities / Las Vegas / Orlando / Dallas / OKC, "open nationwide"), never a default
filter. Do NOT silently add a `regions:"United States of America"` filter the user never
asked for. Only apply a location filter if the user explicitly requests a narrower slice.

This supersedes the "161 US companies ← exact ICP slice" wording in
`references/yc-directory-algolia.md` — the correct default pull is the full 50–200 band,
all locations.

## Corrected counts (team_size 50–200, all locations)

- 616 = the 50–200 employee band (the pull).
- 463 = + Active.
- 218 = + Active + Hiring.
- 209 = international (non-US) within the band.
- 161 = + Active + Hiring + US — OPTIONAL slice only, not the default.

## Pull artifact (verified working)

- Script: `~/.hermes/profiles/altair/scripts/yc_directory_pull.py`
- Loads into SQLite table `yc_companies` (in `ecosystem_central.db`), separate from the
  legacy `companies` table. Idempotent upsert (`ON CONFLICT(yc_id) DO UPDATE`); stores
  every field plus a `raw` JSON backup so no data is lost even if a field is missed.
- Result: 616 rows, team_size 50–200, all locations.
- Schema: `yc_id, name, slug, website, team_size, batch, status, industry, subindustry,
  all_locations, regions, is_hiring, one_liner, long_description, tags, top_company,
  launched_at, former_names, nonprofit, logo_url, raw, fetched_at`.
- Known gap: PNOĒ (slug `pnoe`) has empty `website` + missing logo in YC's own record —
  a YC data gap, not a pull bug. Verification enforces "only the PNOĒ record may lack a
  website" so a real regression can't hide.
