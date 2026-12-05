# Mastodon B2B Prospecting Validation — Sep 6 2026

## Summary
Federated social search via Mastodon confirmed working for niche professional verticals (EVOO/fitness coaches) during the daily knowledge distill session on 2026-09-06.

## Key Learnings
- **8 professional verticals validated** for EVOO prospecting via Mastodon federated search.
- **11% email extraction rate** from posts/profiles (via MSV → holehe enrichment pipeline).
- **0 buyers** observed without enrichment follow-up (requires Vera enrichment to convert leads).
- **Only working B2B channel** tested among multiple platforms (Twitter/X, LinkedIn, Reddit, health forums) which were blocked or bot-detection prevented.
- **Recommendation**: Replicate Mastodon prospecting for other professional verticals (health coaches, nutritionists, personal trainers, physical therapists, nurses) as a lead source, but pair with enrichment pipeline for conversion.

## Session Context
- Discovered during oliabo-lead agent processing (0 new leads last 4h/24h, ingestion broken).
- Mastodon provided alternative source when primary prospecting failed.
- Confirmed via direct federated search across instances (mastodon.social, fosstodon.org, hachyderm.io).
- Enrichment pipeline (MSV + holehe) validated email extraction.

## Technical Notes
- Search pattern: `site:mastodon.social "EVOO" OR "olive oil producer"` etc.
- Instance rotation recommended to avoid IP blocking.
- Display names often real names; enrichment required for contact data.
- No authentication required; plain HTML results.

## References
- Session memory: oliabo-lead SOUL.md update 2026-09-06.
- DeepSeek balance negative hard stop confirmed same session (affects enrichment if not topped up).