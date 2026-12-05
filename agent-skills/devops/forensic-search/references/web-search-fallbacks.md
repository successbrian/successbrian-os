# Web Search Fallbacks & Working Endpoints

Verified 2026-09-14 (Altair, researching "AI bubble"). When the configured
`web_search` / `web_extract` backends return junk or error, these direct-API
routes are reliable and dependency-free.

## Working SearXNG endpoint (agent instance)

```
http://100.118.196.66:8888/search?format=json&q=<urlencoded-query>
```

This is the "agent SearXNG" documented in `profiles/altair/AGENTS.md`
("SearXNG — http://100.118.196.66:8888 (web search for agents)"). It returns
real results in `.results[]` with `title` + `url`. Send a browser User-Agent.

Known-good fetch (avoid `curl | python3` — the security scanner flags piping
downloads straight to an interpreter; fetch to a file or use a python urllib
fetch instead):

```bash
curl -s "http://100.118.196.66:8888/search?format=json&q=AI%20bubble%202026"
```

## Local SearXNG (docker `searxng-alpha`) — avoid for general search

```
http://localhost:8891/search?format=json&q=...
```

Docker container `searxng-alpha`, config at `/opt/searxng-config/settings.yml`,
which `keep_only`s three engines: `hn_algolia`, `bing`, `qwant`. bing + qwant
are unresponsive, so general queries return `[]` or a handful of generic AI
landing pages (openai.com, gemini.google.com, chatgpt.com, perplexity.ai …).
Only hn_algolia works here. This instance is why `web_search` sometimes
"returns" results that are actually just the top AI-vendor homepages — it is
not a real result set.

## Direct API fallbacks (environment-independent, always work)

### Wikipedia plaintext extract
```bash
curl -s "https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1&titles=AI_bubble"
# -> .query.pages.<id>.extract   (full plaintext article body)
```
Best first move for any encyclopedic/timeline/market topic: cheap, current,
unblocked, no API key. The "AI bubble" and "AI build-out financing" articles
were updated through Aug 2026 and were the single best sources this session.

### Hacker News thread via Algolia items API
```bash
curl -s "https://hn.algolia.com/api/v1/items/<item_id>"
# -> .title .author .points .url .text .children[] (nested comment tree)
```

### HN search via Algolia
```
https://hn.algolia.com/api/v1/search?query=<terms>
```

## Pattern to remember

1. Broad query -> agent SearXNG (8888).
2. Encyclopedic/timeline topic -> Wikipedia extract API (best signal-per-request).
3. Current expert sentiment on a specific thread -> HN Algolia items API.
4. `web_extract` with a SearXNG-only extract backend errors out ("SearXNG is a
   search-only backend and cannot extract URL content") — for raw page content
   fall back to `curl`/`browser_navigate` on the specific URL, or the Wikipedia
   extract API which already returns clean text.
5. **Competitive product research when `web_search` is broken** (verified
   2026-09-17): use `browser_navigate` to Bing search URLs to *discover*
   candidate product URLs, then navigate *directly* to each product's site
   (home page + `/pricing`) for verification. Bing result listings often fail to
   render in browser snapshots (page chrome only), but direct product-site
   navigation is highly reliable and yields full pricing/features content.
   - Discovery: `https://www.bing.com/search?q=<urlencoded-query>`
   - Verification: `https://<product-domain>` then `https://<product-domain>/pricing`
   - This pattern successfully verified 7 AI employee/executive SaaS products
     (Lindy, Agent.so, Manus, Forethought, Relevance AI, Gumloop, CrewAI) in one
     session when `web_search` returned junk.
   - Caveat: parked/defunct domains (e.g., clickstaff.ai, adept.technology) and
     Cloudflare-protected sites (e.g., decagon.com) will fail verification —
     treat as dead ends, not evidence.

## Identifying a person / concept + verifying real implementations (verified 2026-09-15)

When the goal is "who said/created X" or "does a real tool for X exist and how
does it work" — and general search is polluted — the GitHub API is the highest
signal-per-request fallback. No auth needed, returns clean JSON:

```bash
# Find real implementations of a concept (name, description, owner, url)
curl -s "https://api.github.com/search/repositories?q=board+of+AI+agents&per_page=20" -A "Mozilla/5.0" \
  | grep -E '"full_name"|"description"' | head -60
```

Then pull the actual mechanism straight from the repo (try `main` then `master`):

```bash
curl -s "https://raw.githubusercontent.com/<owner>/<repo>/main/README.md" -A "Mozilla/5.0" | head -c 3500
curl -s "https://raw.githubusercontent.com/<owner>/<repo>/master/README.md" -A "Mozilla/5.0" | head -c 3500
```

The README gives you concrete "how it works" detail (roles, count of agents,
voting/synthesis flow, tech stack) you can cite — far better than a marketing
page. Use `api.github.com/users/<owner>/repos` to enumerate one builder's repos.

### YouTube via browser for talks/presenters

`https://www.youtube.com/results?search_query=<terms>` (browser_navigate) returns
video titles + channel names + descriptions even when text search engines are
junk. Good for finding a talk/podcast episode and reading its chapter list, which
often names the speaker and spells out the concept.

### Skip these (rate-limit / no-signal, don't burn time)

- DuckDuckGo `html.duckduckgo.com` / `lite.duckduckgo.com` → CAPTCHA/"here" after a
  couple of curl requests.
- Google search (curl AND browser) → CAPTCHA / `sorry/index`.
- Bing → ignores quoted phrases, returns generic AI-vendor homepages.
- Brave / Mojeek → empty for exact-phrase queries.
- X/Twitter search → login wall (no public search).

When you cannot verify a specific person's name this way, say so explicitly and
report the concept-level findings + cite the GitHub repos you did verify — never
invent a name.
