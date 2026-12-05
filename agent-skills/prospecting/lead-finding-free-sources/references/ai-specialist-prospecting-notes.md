# AI Specialist Scout - Operational Notes (June 27, 2026)

## Target Niches
- Prompt engineers (ChatGPT, Claude, Gemini, Midjourney)
- AI enthusiasts and hobbyists
- AI researchers and educators
- LLM specialists and consultants
- AI tool creators and bloggers

## Working Search Patterns

### Individual Experts (LinkedIn, YouTube, Blogs)
- `"prompt engineering expert" author blog contact email`
- `"prompt engineering consultant" contact` 
- `"Anthropic prompt engineering team" contact`
- `"prompt engineering newsletter author" email`
- `"AI YouTube creator" prompt engineering contact`

### Platform Creators
- `Jeff Su YouTube Channel` → jeff@jeffsu.org (from channel description)
- `Ania Kubow codewithania.com` → team@codewithania.com
- `Catalin Ciocea Substack` → catalin@promptengineering.ninja
- `Arthur Dosik AI consultant` → arthur@arthurdosik.com

## Sources That Yield Contact Emails

| Type | Platform | Yield Rate | Notes |
|------|----------|------------|-------|
| Newsletter authors | Substack | HIGH | Easy to find author bios with emails |
| YouTube educators | YouTube | HIGH | Contact emails in channel descriptions/about pages |
| Researchers | GitHub, blogs | HIGH | Contact info in author bios, often personal sites |
| Consultants | Personal sites | HIGH | Dedicated contact pages |
| Corporate teams | Anthropic, etc. | MEDIUM | LinkedIn profiles often show "Email or phone" |
| Pinterest profiles | Pinterest | HIGH | `site:pinterest.com "prompt engineer" contact` uncovers profiles with visible emails |
| Freelancer directories | remoteAi.io, linktr.ee | MEDIUM | Some profiles list emails openly |

## Query Limitations

DuckDuckGo search backend can timeout on queries with >3-4 OR operators. Use focused single-concept queries instead.

**Timeout-prone:** `"prompt engineer" AND "AI enthusiast" AND "contact" AND "email"`

**Working alternatives:**
- `"prompt engineer" site:pinterest.com`
- `"prompt engineer" "ai enthusiast" contact`
- `"Andrew Mayne" "OpenAI" "prompt engineer"` (high-profile targets)
- `intitle:"prompt engineer" "AI specialist" contact`

## Pitfall: Low Email Exposure on Personal Sites

**Discovery (June 27, 2026):** Most personal portfolio sites (vnykux.com, neolab.vercel.app, alan-david-portfolio.dev) don't expose emails in plain HTML. Contact info is often hidden behind forms on JS-heavy sites.

**Workaround:** Search for profiles on simpler platforms (Pinterest, some Vercel/Netlify sites) where contact info is more visible. Use `site:pinterest.com`, `site:remoteAi.io`, and individual creator sites.

## High-Value Target Examples Found

1. **Andrew Mayne** - OpenAI's original/first prompt engineer, WSJ bestselling author, podcast host. Found via `"Andrew Mayne" "prompt engineer" "OpenAI"` search. No public email found; likely reachable via speaking agency.

2. **Akhila Master** - Blogger, prompt engineer, AI enthusiast. Email: akhilatmasteratai@gmail.com from Pinterest profile.

3. **Vikas Bhardwaj** - Promptology.in contributor, prompt engineer and AI enthusiast. Multiple articles published.

4. **Divye Manral** - AI integration and prompt engineering specialist (Python, data science, ML). Listed on remoteAi.io talent directory.

5. **Shahrukh** - Creator of PromptSpace.in, AI researcher and prompt engineer since 2024. 159+ articles published.

## Database Insertion Pattern

```sql
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('First', 'Last', 'ai-scout', ARRAY['ai'], 'new');

-- Get ID for email insert
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' LIMIT 1;"

INSERT INTO people.emails (person_id, email, source) VALUES (ID, 'email', 'ai-scout') ON CONFLICT DO NOTHING;
```