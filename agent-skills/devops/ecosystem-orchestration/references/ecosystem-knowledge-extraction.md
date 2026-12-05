# Ecosystem Knowledge Extraction — Daily Distill Methodology

During the daily knowledge distill, each agent's learnings are extracted into `altair.ecosystem_knowledge` for cross-pollination across the ecosystem. This document captures the methodology.

## When to Extract

Every agent rewrite should produce 3-6 ecosystem knowledge entries. The bar for extraction: "Would another agent benefit from knowing this?" If yes, extract.

## Knowledge Types (from CHECK constraint)

| Type | When to Use | Example |
|------|-------------|---------|
| `pipeline_pattern` | A repeatable workflow for finding/processing data | "Cash buyer blitz: SearXNG pattern for city + investor keyword" |
| `market_intel` | Domain-specific market knowledge | "GA vs MN tax systems: redeemable deeds vs forfeiture sales" |
| `technique_won` | Something that worked well | "Deal calculator: Python script for MAO/ARV/profit analysis" |
| `technique_lost` | Something that failed — valuable for others to avoid | Rarely used, but critical when needed |
| `data_quality_fix` | How a data quality problem was solved | "MHBay URL pattern for mobile home price enrichment — fixed 25 NULL prices" |
| `integration` | How two systems were connected | New tool-to-database pipeline |
| `content_idea` | A content/marketing angle discovered | Rare in distill context |
| `agent_lesson` | Operational lesson for agent behavior | "Don't assume agents exist — verify before building" |
| `cross_pollination` | **Most valuable** — a technique from one agent's domain that applies to another | "DealsDesk Buy Score formula translates to real estate deal grading" |
| `config_optimization` | Infrastructure/resource improvement | "train_altair_brain retired: freed 80 CPU load and 17GB RAM" |

## Extraction Process

### Step 1: Scan Dream Summaries
For each agent dream, ask: "What did the agent discover that's specific, transferable, and non-obvious?"

**Don't extract:** "Agent worked hard" or "Agent completed blocks" — these are task updates, not knowledge.
**Extract when:** "Agent found that X technique works for Y domain" — this is knowledge another agent could use.

### Step 2: Look for Cross-Pollination First
The most valuable entries are those that apply across agent boundaries. When scanning:
- If agent A found a grading pattern, could agent B (real estate) use it for their domain?
- If agent B found a data enrichment technique, could agent C use it for their data?
- If agent A discovered a config optimization, could agent B's machine benefit?

Cross-pollination entries get `knowledge_type = 'cross_pollination'` and `linked_agents` set to BOTH source and target agents.

### Step 3: Be Specific
Bad: "Agent learned about mobile home prices"
Good: "MHBay URL pattern analysis: desktop vs mobile pages return different data. Rosemount MN Skyline Lancasters confirmed at 49.9K-59.9K via direct listing URL search."

The detail field should be 2-4 sentences that another agent could actually USE, not a summary they'd have to re-derive.

### Step 4: Assign Keywords
Keywords (TEXT[]) should be lowercase, hyphen-separated, 3-5 per entry. Include:
- The domain: `real_estate`, `dealsdesk`, `infrastructure`
- The technique: `cash_buyer`, `price_enrichment`, `buy_score`
- The geographic/tool scope: `georgia`, `mhbay`, `searxng`

### Step 5: Link Agents
`linked_agents` (TEXT[]) should include:
- The source agent who learned this
- Any agent who could benefit
- Especially set this for cross_pollination entries

## Ranking for Cross-Pollination Value

The most valuable entries in order:
1. **Techniques that cross domains** (Buy Score → Real Estate, SearXNG pattern → Oliabo)
2. **Data quality fixes** that affect all agents using the same data source
3. **Market intel** that changes strategy (GA wholesale legal, tax system differences)
4. **Pipeline patterns** that can be cloned for new markets
5. **Config optimizations** that free resources for everyone

## What NOT to Extract

- Routine status updates ("agent completed block 3")
- Generic observations ("prices vary by location")
- Session-specific transient errors
- Negative claims about tools ("X tool does not work")
- Aspirational goals without evidence
- Content that only makes sense within one agent's specific task context

## Example Entries from Jul 13, 2026 Distill

```
INSERT INTO altair.ecosystem_knowledge 
(distill_date, source_agent, knowledge_type, domain, title, detail, keywords, linked_agents)
VALUES
('2026-07-13', 'real-estate-lead', 'technique_won', 'real_estate',
 'Cash buyer blitz: zero to 11 contacts in one block',
 'Using SearXNG with pattern-search for real estate investor + city, hard money lender + city, we buy houses + city...',
 ARRAY['cash_buyer', 'buyer_blitz', 'searxng_pattern'],
 ARRAY['altair', 'meghan']),

('2026-07-13', 'altair', 'cross_pollination', 'grading',
 'DealsDesk buy score formula applicable to real estate deal grading',
 'The Buy Score pattern (median sold / asking price × condition × liquidity) from eBay grading directly translates to real estate...',
 ARRAY['cross_pollination', 'buy_score', 'real_estate_grading'],
 ARRAY['dealsdesk', 'real-estate-lead']);
```
