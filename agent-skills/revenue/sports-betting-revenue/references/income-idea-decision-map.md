# Brian's Income-Idea Decision Map

Where Brian's income/revenue ideas, decisions, and research live. Use this to answer "what income idea did we discuss / what did we decide" fast, instead of re-digging session history.

## Decision trail (sports betting → options)

1. **Sports betting** — researched Aug 8 2026 → `sports-betting-revenue` skill + `references/research-report-2026-08.md`.
2. **REJECTED ~Aug 2026** — Brian's reason: winning arbitrage/matched bettors get account-limited/banned ("get on the radar of making money → they try hard to get rid of me"). Durable rule: Brian rejects streams where the counterparty can cut him off for winning.
3. **Pivot** — AMD options trading (wheel / covered calls / PMCC) as recurring residual income. Research idea #102 in `public.deep_research_ideas`.

## Where Brian's income decisions live

- **AnythingLLM** (K11 Alpha, localhost:3000) — SQLite at `/home/successbrian/anything-llm/storage/anythingllm.db`.
  - `workspaces` (id ↔ slug; id 10 = personal-finance, id 15 = rural-freeze-prep).
  - `workspace_chats` (prompt / response / workspaceId / thread_id).
  - `workspace_threads` (name / slug / workspace_id), `workspace_documents` (filename / workspaceId).
  - Caveat: notes Brian says "should have been written" may NOT actually have landed — always verify with a SQL LIKE search before assuming.
- **Research-idea queue** — `public.deep_research_ideas` in ecosystem_central (columns: `idea_text`, `theme`, `submitted_by`, `financial_impact`, `status`, `blocked_reason`). CLI: `/home/dealsdesk/scripts/submit_research_idea.py list --status submitted`.
- **Income-stream taxonomy** — `money_flow` table (category CHECK constraint) + `money_flow_systems`; built Aug 23 2026.
- **Session history** — `session_search` (backed by `/home/successbrian/.hermes/profiles/altair/state.db`); raw JSONL under `/home/successbrian/.hermes/profiles/altair/sessions/`.
- **Daily memory** — `/home/successbrian/.hermes/profiles/altair/memory/YYYY-MM-DD.md`.
- **Relevant skills** — `sports-betting-revenue`, `opportunity-vetting`, `money-flow-taxonomy`, `income-stream-taxonomy`, `monetization-manager`.

## Known income streams (taxonomy, Aug 23 2026)

Hardware flipping · AI appliance · GotBackup · Oliabo · CryptoStreemz · MunchEye · brand ambassador · social/content · vibe-coded SaaS · real estate (tax lien / mobile home / wholesale) · trading desk (crypto / forex / stocks-options / commodities) · incubator (pre-revenue) · personal finance (tracking only).
