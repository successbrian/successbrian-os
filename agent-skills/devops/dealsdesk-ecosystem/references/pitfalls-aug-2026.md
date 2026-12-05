# DealsDesk Pitfalls — August 2026 Session

## Outreach Authorization
**NEVER send outreach without Brian.** Do not instruct DealsDesk or any agent to send outreach emails, contact suppliers, or message anyone. Brian Lathe makes that call personally. Drafts can be prepared and flagged for review, but the send command comes from Brian.

Session: Altair told DealsDesk to send outreach to Carrollton seller. Brian rejected: "Brian Lathe makes that call, not altair."

## Test Data in Pricing Tables
`price_reference`, `storage_sourcing_tiers`, and other pricing tables contain stale test data seeded by DealsDesk during development. Always check `fetched_at` or `source` columns before presenting prices as real. If a price has no date, no source URL, or looks suspiciously low/high, it's probably test data. Purge and re-verify with Gemini before trusting.

Session: $18 NVMe, $45 512GB NVMe, and 186 rows in price_reference were all test data. Deleted 345 rows across 11 pricing tables.

## Markdown Files Are Banned
Do not create .md tracker files scattered across the filesystem. All structured knowledge goes into PostgreSQL database tables or AnythingLLM workspaces. If you're writing a .md file to "track" something, use the database instead.

Session: Brian rejected BUILD_TRACKER.md, postgres-server-research.md, and sbos-node-8350k-build.md.
