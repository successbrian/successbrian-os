Web Search Prospecting Limits (Options Trading Scout)

## What web_search CAN do
- Return general web results for keywords, topics, concepts
- Provide definition-style pages (Investopedia, Wikipedia, etc.)
- Search for broad terms and return top 5 results

## What web_search CANNOT do for this task
- Access Reddit user profiles, comments, or post history with contact info
- Extract Twitter bios, follower lists, or tweet author emails
- Retrieve YouTube channel contacts, creator emails, or subscriber data
- Access platform-internal data behind login walls, APIs, or authentication
- Find real people with verifiable names+emails from social platforms

## Confirmed limitation (Sep 2026)
Extensive web_search across multiple queries for "options trading", "covered calls", "wheel strategy" + "email", "contact", "newsletter", "substack" on Reddit, Twitter, YouTube returned only general/reference pages — no platform user profiles with names+emails. This is a tool capability boundary, not a workflow failure.

## DB insertion pattern (provided by user)
The 3-step pattern using placeholder values 'Fn', 'Ln', 'e':
1. INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','options-scout',ARRAY['options_trading'],'new');
2. SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;
3. INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','options-scout') ON CONFLICT DO NOTHING;

## Existing options-scout entries in people_unified
Confirmed entries exist with source='options-scout' using bot/agent usernames:
- decay-derby-bot / bot@decay-derby.io
- Invest-Pi-Bot / investpi-bot@pokepi.local
- thammo4 / thammo4@uic.edu
- razor-ramon71 / olivram71@gmail.com

These are automated accounts, not individual people found via social platform prospecting.

## Key takeaway for future sessions
When tasked with finding prospects with names+emails from Reddit/Twitter/YouTube via web_search, expect tool capability limitations. Alternative approaches:
- Use platform-specific APIs (Reddit API, Twitter API v2, YouTube Data API) with proper auth
- Leverage dedicated prospecting skills (general-scout:podcast-rss, general-scout:licensing-board) for email extraction from those sources
- Accept that web_search alone cannot fulfill the "names+emails from social profiles" requirement