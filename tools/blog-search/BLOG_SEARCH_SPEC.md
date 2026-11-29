# Multiple Blog Search — Spec

**Status:** SPEC ONLY (Brian's order, 2026-11-29 12:46 CST; staged into the PM
queue the same day, registration only — nothing in this document is built yet,
and this staging published nothing).
**Home when built:** `successbrian-os/tools/blog-search/` on alpha.
**Goal of record:** `successbrian_os.sbos_goals` row "Multiple Blog Search"
(slug `blog-search`).
**Public face:** a central search page — candidate home
`search.successbrian.com` (ASSISTANT DESIGN DEFAULT — see §7 for the domain
dependency; the registration of successbrian.com is OPEN awaiting Brian's go,
and this design does not assume it).
**Sits beside:** the Ecosystem Events System
(`tools/events/EVENTS_SYSTEM_SPEC.md`) — this system is modeled on it: one
central registry every surface points to. It also sits inside the One
Integrated Content System (`tools/content/CONTENT_SYSTEM_SPEC.md`) — search
is a reader surface the content system measures, and a query-intel source it
consumes.

## The order (Brian, 2026-11-29 12:46 CST)

> "just like events, let's build a multiple blog search tool"

**The analogy is the founding statement.** Just as the events system is ONE
registry of events that all of Brian's blogs, websites, and tools point to,
the blog search is ONE search across ALL of Brian's blogs: a reader searches
once and gets results from across the fleet, instead of searching one blog at
a time. Today each Wix blog searches only itself (or not at all); a reader on
one blog has no way to find a post that lives on another. This system is the
ONE index of every post on every blog; every blog, website, and tool carries
a search box that queries that single index; and what readers search for —
including what they search for and do not find — becomes intel for the
content system.

Everything below the founding statement that Brian has not himself ruled is
an **ASSISTANT DESIGN DEFAULT**, labeled as such. It is design material for
the build steps, never a ruling.

## Day-one baseline (verified on alpha, 2026-11-29)

Labeled as the day-one baseline — the fleet as it stands at spec time:

- `campaignsdesk.publications`: **27 Wix blogs** registered (platform
  `wix_blog`); **2 active** — `wix-sbos` (SuccessBrian OS,
  https://aiprofits2025.wixsite.com/successbrian-os) and `wix-trafficstreemz`
  (TrafficStreemz, https://aiprofits2025.wixsite.com/trafficstreemz).
- **26 published posts exist today, all on the SBOS blog**
  (`campaignsdesk.renditions`: 26 rows state `published`, all publication
  `wix-sbos`; `wix-trafficstreemz` has 0 renditions ever). The other 25
  registered blogs have no published posts yet — the index starts small and
  grows with the fleet; it is designed for the fleet Brian is building, not
  only the two live blogs.
- Content spine: `campaignsdesk.renditions` 47 rows total;
  `campaignsdesk.article_ideas` 125 rows, all at stage `idea` — the intake
  the zero-result list feeds (§4).
- Measurement join point exists: `successbrian_os.reach_daily_activity`
  (174 rows) already joins blog views, contacts, email, and linktrack clicks.

## 1. The model: ONE index (ASSISTANT DESIGN DEFAULT)

A post is indexed **once** in a single ecosystem-owned index. Each index
record carries:

- title; the blog it lives on (a reference into
  `campaignsdesk.publications` — the publications registry stays the one
  spine of surfaces; this system keeps no parallel blog list of its own);
- canonical URL on that blog;
- excerpt / summary text;
- topics (from the post's own categories/tags where the blog exposes them);
- audience where the content system's records carry it;
- published date; last-seen-alive timestamp from the crawler.

The index is built by **crawling each blog's public surfaces on a
schedule** — sitemap first where the blog exposes one, then feed, then post
pages (ASSISTANT DESIGN DEFAULT; cadence is an open question, §8). Only
public posts are indexed (§6). A post that disappears from its blog leaves
the index at the next crawl — the index mirrors the public fleet, it never
becomes a second copy of the content.

**Storage (ASSISTANT DESIGN DEFAULT):** Postgres full-text search inside
SBOS's own Postgres is the in-stack default candidate — the index lives
beside the publications registry and the measurement tables, owned outright,
no per-query cost, no outside dependency. An external search SaaS (hosted
search services of the Algolia class) is named only as an alternative: it
buys managed relevance and hosted UI at the price of the index living
outside the ecosystem, a recurring bill, and reader queries leaving Brian's
systems. The choice is a build-step decision (s1), recorded there — this
spec states the trade-off, it does not pick.

## 2. ONE search face (ASSISTANT DESIGN DEFAULT)

- **Central search page** — one page that searches the whole fleet, with
  the filters of §3. Candidate home `search.successbrian.com` (see §7 —
  dependency, not an assumption). Until a public-face home is settled, the
  search face can live on an existing ecosystem surface; the home is an
  open question (§8), the singleness of the search is not.
- **Surface blocks** — an embeddable search box/block for every blog, site,
  and tool, mirroring the events system's s4 surface-block pattern: the
  block lives on the surface, the query runs against the ONE index, results
  are fleet-wide (a blog's own block may default its filter to that blog —
  §3 — but the fleet is always one click away). A change to the index or
  the ranking is made once, centrally, and every block inherits it — the
  same one-edit-propagates property the events registry has.

## 3. Filters (ASSISTANT DESIGN DEFAULT — the events §3A pattern)

- **By blog:** the reader can search one blog, the whole fleet, or — where
  the content system groups blogs — a related group.
- **By topic / audience:** where index records carry topics, results can be
  narrowed by topic.
- **Filtered views are stable shareable URLs** (the events §3A property): a
  link can point at "search the fleet for X" or "search these blogs for Y"
  and keep working.
- Blocks default to their surface's blog filter; the central page defaults
  to the whole fleet.

## 4. Searches are intent data (design element, tied to the events/intent system)

- Every search against the index is recorded as **aggregate intel**: the
  query text, the filter scope, the result count, and which results were
  clicked. **Anonymous / aggregate by default.** A search is attached to a
  person only through the standing signal-gated identity rules of the
  events/visitor-identification design (a tracked link, a registration, a
  form) — never from a bare search, no fingerprinting.
- **Zero-result searches are the content-gap list:** what readers asked the
  fleet for and did not find is filed as intel into the content system's
  idea intake (`campaignsdesk.article_ideas`, source-tagged as search-gap)
  and read by readership analysis — the demand side of the fleet, stated by
  the readers themselves. This is the search system's join into the content
  system, the way event intent joins the events system.
- Query intel enriches; it never triggers outreach (the standing
  enrichment ≠ reach-out separation governs here as everywhere).

## 5. Measurement (ASSISTANT DESIGN DEFAULT)

Search volume, top queries, zero-result rate, and click-through to posts
join the content system's analytics at the same join point the events
system uses (`successbrian_os.reach_daily_activity` and the content
system's readership layer): search is one more reader signal on the
**visits → contacts → revenue** chain — a search that lands a reader on the
right post is a visit the fleet would otherwise have lost, and a
zero-result search is a visit that names its own missing article.

## 6. Constraints (carried over, standing)

- **successbrianvps.com is never a public surface** (Brian's ruling,
  2026-11-28) — the search face and blocks never live there.
- **Nothing auto-publishes.** The index only mirrors posts already public;
  surfacing search blocks on a blog is a surface change under the standing
  release gates, prepared — not pushed live by this system on its own.
- **The blogs remain separate marketing assets** (Brian's ruling,
  2026-10-27): search joins them at the reader layer only. It does not
  merge blogs, move posts, or make one blog the owner of another's content;
  every result links to the post on its own blog.
- **Index only public posts.** Drafts, parked renditions, and anything not
  live on its blog are not indexed.

## 7. The domain dependency (open — Brian's call, not assumed)

The candidate public-face home `search.successbrian.com` depends on the
registration of **successbrian.com**, which is **OPEN and awaiting Brian's
go** (verified unregistered and available 2026-11-28; the naming map
assigns www → Substack and os. → the SBOS blog, both already Brian's).
This spec names the dependency only. The design works with another interim
home; nothing in the build chain spends money or registers anything.

## 8. Open questions (for the build steps / the plan — not decided here)

1. Public-face home: `search.successbrian.com` if and when the domain
   lands, or an interim home on an existing surface first?
2. Index technology: Postgres full-text in-stack (the default candidate)
   vs an external search SaaS — decided at s1 with the trade-off in §1 on
   the table.
3. Crawl cadence: how often the crawler re-walks the fleet (daily is the
   events-cadence-shaped default candidate; s1/s2 settle it against Wix's
   published crawl etiquette and the fleet's posting pace).
4. Topic source: blog-native categories/tags where exposed vs the content
   system's own topic records — s1 reconciles, as the content chain's s1
   reconciles its two planners.
5. Group filters: which blog groupings (by audience? by desk?) the §3
   group filter offers — follows the content system's publication groups
   when they exist.

## Staging (2026-11-29, registration only)

- PM project `sbos-blog-search` (priority 50, origin brian): umbrella
  `blog-search` DONE at registration → s1 inventory-and-index-design →
  s2 index-builder (crawler) → s3 search-face → s4 surface-blocks →
  s5 query-intel-join → s6 measurement-join → s7 qa.
- sbos_goals row "Multiple Blog Search" (slug `blog-search`, high, active,
  owner spencer).
- Atlas node `sys:blog-search`; edges: serves → `proj:blog-network`,
  extends → `doc:blogging-flow`.
- QA checks (weekly, PENDING BUILD, enabled at s7):
  `blog-search-index-current` (the index covers every published post on
  every registered blog) and `blog-search-zero-results-reviewed`
  (zero-result queries are captured and filed as content-gap intel).

## Addendum — 2026-11-29: DashNex face layer + published-only store (Brian, via Spencer)

Brian (2026-11-29): the search face is built on the DashNex Business Platform, as one module of ONE DashNex business that serves the public face layer — blog events, blog search, his business sign-up (join) page, and the go link system (the go system entered as Brians maybe; under the MAYBE RULE Spencer assessed it 98% like and it is built in — see the events spec addendum for the guardrail).

Brians design for the index (2026-11-29, his words in substance): published articles are stored in the DashNex apps SQLite database — a record is created at publish time only, carrying title, blog ref (into campaignsdesk.publications), the URL where the article is published, excerpt, topics, and date. Articles in planning or waiting to be published are NEVER written to this store, so the search tool cannot confuse published with planned — separation by construction, not by a status flag. The alpha publications registry stays the canonical record; this store is the published-only index, reconciled against the registry (the 26 live wix-sbos posts seed it). The related-articles service reads this same store (it can never surface a draft), and the events pages recent-posts block pulls from it too. Searches stay local to the DashNex app (no per-query hop to alpha); zero-result searches still flow back to alpha as the content-gap list.
