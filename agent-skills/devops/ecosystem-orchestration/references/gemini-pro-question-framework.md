# Gemini Pro Question Framework — Aug 8, 2026

## When to Use Gemini Pro

Gemini Pro excels at synthesizing broad research questions that web scrapers and SearXNG can't answer. Use it when:
- The question requires reasoning across multiple disconnected sources
- Web search returns garbage (SearXNG is search-only, unreliable for crypto/MLM queries)
- You need a synthesized summary of a YouTube video transcript
- You need current-year intelligence that requires model-scale reasoning

## Question Templates by Domain

### MLM Intelligence
1. "What are the top 20 MLM companies by revenue in 2026? Which have the best distributor retention rates?"
2. "Which MLM companies have been flagged by the FTC or state AGs for investigation in the last 12 months?"
3. "Who are the top 50 MLM recruiters who have publicly left their company in the last year, and where did they go?"
4. "What is the complete list of [COMPANY] promoters with their social media handles, known locations, and current activity?"
5. "What new MLM launches are trending right now that haven't yet been reviewed by BehindMLM?"

### Matched Betting / Sports Revenue
6. "Which online sportsbooks accept players from states with no legal sports betting via any workaround?"
7. "What are the top 10 odds-matching software options in 2026 with pricing, features, and MLM/affiliate status?"
8. "What is the realistic monthly profit from matched betting with a $1,000 bankroll across all available sportsbooks in 2026?"
9. "Which sports betting affiliate programs pay the highest revenue share for a small audience?"

### Crypto / Revenue
10. "What are the top 10 highest-paying crypto exchange affiliate programs in 2026 with rates and cookie durations?"
11. "Which crypto airdrops and testnets are currently active that require zero capital to participate?"
12. "What's the complete list of active crypto MLM/ponzi schemes operating right now that haven't collapsed yet?"

### Content & SEO
13. "What are the top 20 highest-volume, lowest-competition SEO keywords for 'make money online' content in 2026?"
14. "Which blog niches have the highest affiliate commission rates per conversion right now?"

### Hardware / Deals
15. "What are the most undervalued enterprise server models on the used market right now?"
16. "Which GPUs under $200 have the best resale value vs eBay sold prices?"

## Video Intel Pattern

When Brian shares a YouTube URL, ask Gemini Pro for a summary. Format:
"Here is a summary of the video you shared: [title, channel, duration, key claims, costs, structure, testimonials]"

Then log the intel to `altair.event_log` and relevant domain tables (mlm_companies, crypto_projects, etc.).

## Anti-Patterns

- Don't use Gemini for data that should be in PostgreSQL — query the database first
- Don't ask Gemini to "verify" something that our own scrapers should check
- Gemini intel is directional — always cross-reference against BehindMLM and our own scrapes
