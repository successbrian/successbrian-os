#!/usr/bin/env python3
"""blog_search.py - B57 piece 1 (Multiple Blog Search: the post index).

Brian's order 2026-11-29: "just like events, let's build a multiple blog
search tool" (tools/blog-search/BLOG_SEARCH_SPEC.md). This piece builds
the ONE ecosystem-owned index of published posts + fleet search over it
+ aggregate query intel, inside SBOS Postgres (spec s1 in-stack default;
the DashNex published-only store in the spec addendum reconciles against
this registry-side index when that face is built).

Published-only by construction (spec s6 + addendum): sync indexes ONLY
renditions in state='published' with a title and a publish_log URL, and
deletes index rows whose rendition left that state. Drafts/planned
posts are never written here, so search cannot surface them.

Query intel is aggregate only (spec s4): query text, scope, result
count. No person, no fingerprint. Zero-result searches are flagged -
that list is the content-gap feed for later pieces.

Usage:
  blog_search.py --init            create tables (idempotent)
  blog_search.py --sync            rebuild index from published renditions
  blog_search.py --status          index + query-intel counts
  blog_search.py --intake-zero-results
                                   file zero-result queries into
                                   campaignsdesk.article_ideas (origin
                                   'search-gap', spec s4), idempotent
  blog_search.py --fresh-check [--max-age-min N]
                                   exit 0 iff the index was synced
                                   within N minutes (default 720);
                                   sync runs on a 6-hourly alpha cron
                                   (B57 piece 3), so a stale index
                                   means the cadence broke
  blog_search.py --measure [--days N]
                                   search volume / zero-result rate /
                                   top queries joined by day to
                                   reach_daily_activity (spec s5:
                                   visits -> contacts); a day with
                                   no reach row prints 'unmeasured',
                                   never zero
  blog_search.py --crawl-discover  walk each active blog publication's
                                   public feed/sitemap (spec s2 crawler),
                                   record discovered post URLs in
                                   blog_search_discovered, and report
                                   which are not yet in the index
                                   (posts published outside renditions);
                                   and prune crawl-sourced index rows
                                   whose post disappeared from the
                                   surface (spec s2: the index mirrors
                                   the public fleet)
  blog_search.py --promote-discovered
                                   promote discovered public posts
                                   (titled, not yet indexed) into the
                                   index as source='crawl' rows, so
                                   posts published outside renditions
                                   are findable; idempotent, never
                                   overwrites a rendition-backed row
  blog_search.py search QUERY [--blog REF] [--limit N] [--no-record]
  blog_search.py --export-dashnex-store [--store PATH]
                                   write the DashNex published-only
                                   store (spec addendum 2026-11-29)
                                   as a SQLite file from the index:
                                   title, blog_ref, url, excerpt,
                                   topics, published_at. Published-
                                   only by construction - the source
                                   is the index, which never holds
                                   drafts/planned posts. Alpha-side
                                   export only; loading it into the
                                   DashNex app is a separate step.
  blog_search.py --dashnex-reconcile [--store PATH]
                                   compare the exported store against
                                   the live index (missing / extra /
                                   changed rows); exit 1 on drift, so
                                   a stale or tampered store is loud
  blog_search.py --export-search-face [--face PATH]
                                   write the central search face
                                   (spec s2/s3) as one self-contained
                                   HTML file from the published-only
                                   index: fleet search, blog filter,
                                   shareable ?q=&blog= URLs. Prepared
                                   artifact only - publishing it to a
                                   public home is a separate, gated
                                   step (spec s6/s7), never done here
  blog_search.py --search-face-check [--face PATH]
                                   exit 1 if the exported face is
                                   missing or no longer carries every
                                   live index URL (drift is loud)
  blog_search.py --export-search-blocks [--blocks-dir PATH]
                                   write one embeddable search block
                                   per blog in the index (spec s2
                                   surface blocks): fleet-wide data,
                                   default filter = that blog, an
                                   all-blogs toggle. Prepared
                                   artifacts only - putting a block
                                   on a live surface is a separate,
                                   gated step (spec s6), never here
  blog_search.py --search-blocks-check [--blocks-dir PATH]
                                   exit 1 if any blog's block is
                                   missing/stale or an extra block
                                   file lingers (drift is loud)
  blog_search.py --selftest
"""
import argparse
import html as html_mod
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

DB = ["psql", "-d", "ecosystem_central", "-Atq", "-v", "ON_ERROR_STOP=1"]

DDL = """
create table if not exists campaignsdesk.blog_search_index (
  rendition_id integer primary key,
  publication_ref text not null,
  publication_name text,
  title text not null,
  url text not null unique,
  excerpt text,
  audience text,
  published_at timestamptz,
  indexed_at timestamptz not null default now(),
  search_vector tsvector generated always as (
    to_tsvector('english',
      coalesce(title,'') || ' ' || coalesce(excerpt,'') || ' ' ||
      coalesce(publication_name,''))
  ) stored
);
create index if not exists blog_search_index_vector_gin
  on campaignsdesk.blog_search_index using gin (search_vector);
create table if not exists campaignsdesk.blog_search_queries (
  id bigserial primary key,
  query text not null,
  scope_ref text,
  result_count integer not null,
  zero_result boolean not null,
  searched_at timestamptz not null default now()
);
alter table campaignsdesk.blog_search_queries
  add column if not exists idea_id integer;
alter table campaignsdesk.blog_search_queries
  add column if not exists filed_at timestamptz;
alter table campaignsdesk.blog_search_index
  add column if not exists source text not null default 'rendition';
do $$
begin
  if exists (select 1 from pg_constraint
             where conrelid = 'campaignsdesk.blog_search_index'::regclass
               and conname = 'blog_search_index_pkey'
               and pg_get_constraintdef(oid)
                   = 'PRIMARY KEY (rendition_id)') then
    alter table campaignsdesk.blog_search_index
      drop constraint blog_search_index_pkey;
    alter table campaignsdesk.blog_search_index
      add primary key (url);
  end if;
end $$;
alter table campaignsdesk.blog_search_index
  alter column rendition_id drop not null;
create unique index if not exists blog_search_index_rendition_uidx
  on campaignsdesk.blog_search_index (rendition_id)
  where rendition_id is not null;
create table if not exists campaignsdesk.blog_search_discovered (
  url text primary key,
  publication_ref text not null,
  title text,
  source text not null,
  discovered_at timestamptz not null default now(),
  last_seen_at timestamptz not null default now()
);
"""

SYNC = """
insert into campaignsdesk.blog_search_index
  (rendition_id, publication_ref, publication_name, title, url,
   excerpt, audience, published_at, indexed_at, source)
select r.id, p.ref, p.name, ci.title, pl.url, ci.thesis, r.audience,
       pl.published_at, now(), 'rendition'
from campaignsdesk.renditions r
join campaignsdesk.publications p on p.id = r.publication_id
join campaignsdesk.content_items ci on ci.id = r.item_id
join campaignsdesk.publish_log pl on pl.rendition_id = r.id
where r.state = 'published' and ci.title is not null and pl.url is not null
on conflict (url) do update set
  rendition_id = excluded.rendition_id,
  publication_ref = excluded.publication_ref,
  publication_name = excluded.publication_name,
  title = excluded.title,
  excerpt = excluded.excerpt, audience = excluded.audience,
  published_at = excluded.published_at, indexed_at = now(),
  source = 'rendition';
delete from campaignsdesk.blog_search_index i
where i.source = 'rendition' and not exists (
  select 1 from campaignsdesk.renditions r
  join campaignsdesk.publish_log pl on pl.rendition_id = r.id
  where r.id = i.rendition_id and r.state = 'published'
    and pl.url = i.url);
select count(*) from campaignsdesk.blog_search_index;
"""


def run(sql, variables=None):
    cmd = list(DB)
    for k, v in (variables or {}).items():
        cmd += ["-v", f"{k}={v}"]
    out = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def scalar(sql, variables=None):
    rows = run(sql, variables)
    return rows[0] if rows else ""


def init():
    run(DDL)
    print("BLOG_SEARCH_INIT_OK")


def sync():
    run(DDL)
    n = scalar(SYNC)
    print(f"BLOG_SEARCH_SYNC_OK indexed={n}")
    return int(n)


INTAKE = """
with groups as (
  select lower(btrim(query)) as qnorm,
         min(query) as query,
         scope_ref,
         count(*) as searches,
         min(searched_at) as first_at,
         max(searched_at) as last_at
  from campaignsdesk.blog_search_queries
  where zero_result and filed_at is null
  group by lower(btrim(query)), scope_ref
),
existing as (
  select g.*, a.id as existing_id
  from groups g
  left join campaignsdesk.article_ideas a
    on a.origin = 'search-gap'
   and a.evidence->>'query_norm' = g.qnorm
   and coalesce(a.evidence->>'scope_ref','') = coalesce(g.scope_ref,'')
),
inserted as (
  insert into campaignsdesk.article_ideas
    (raw_idea, serves_kind, serves_ref, format, reasoning, origin, evidence)
  select 'Search gap: readers searched the blog fleet for "' || e.query ||
         '" and found nothing' ||
         case when e.scope_ref is null then ''
              else ' (scoped to ' || e.scope_ref || ')' end,
         'blog_search', e.scope_ref, 'article',
         'Zero-result fleet search x' || e.searches ||
         ' (first ' || e.first_at || ', last ' || e.last_at ||
         '). Content-gap intel per BLOG_SEARCH_SPEC s4: the missing ' ||
         'article readers asked for. Nothing auto-publishes; ' ||
         'CampaignsDesk judges whether it becomes an article.',
         'search-gap',
         jsonb_build_object('source','blog_search_zero_result',
                            'query', e.query, 'query_norm', e.qnorm,
                            'scope_ref', e.scope_ref,
                            'searches', e.searches,
                            'first_at', e.first_at, 'last_at', e.last_at)
  from existing e where e.existing_id is null
  returning id, evidence->>'query_norm' as qnorm,
            evidence->>'scope_ref' as scope_ref
),
resolved as (
  select e.qnorm, e.scope_ref,
         coalesce(e.existing_id, i.id) as idea_id,
         (e.existing_id is null) as is_new
  from existing e
  left join inserted i on i.qnorm = e.qnorm
    and coalesce(i.scope_ref,'') = coalesce(e.scope_ref,'')
),
marked as (
  update campaignsdesk.blog_search_queries q
  set idea_id = r.idea_id, filed_at = now()
  from resolved r
  where q.zero_result and q.filed_at is null
    and lower(btrim(q.query)) = r.qnorm
    and coalesce(q.scope_ref,'') = coalesce(r.scope_ref,'')
  returning q.id
)
select (select count(*) from resolved where is_new) || '|' ||
       (select count(*) from marked);
"""


def intake_zero_results():
    """File unfiled zero-result queries as search-gap article ideas.

    One idea per (normalized query, scope); a repeat of an already-filed
    query reuses its idea instead of duplicating it. Idempotent: a second
    run with no new zero-result searches files 0.
    """
    run(DDL)
    filed, marked = scalar(INTAKE).split("|")
    print(f"BLOG_SEARCH_INTAKE_OK filed={filed} marked={marked}")
    return int(filed), int(marked)


def status():
    run(DDL)
    total = scalar("select count(*) from campaignsdesk.blog_search_index;")
    per = run("select publication_ref||'='||count(*) "
              "from campaignsdesk.blog_search_index "
              "group by publication_ref order by 1;")
    queries = scalar("select count(*)||'/'||count(*) filter (where zero_result) "
                     "from campaignsdesk.blog_search_queries;")
    unfiled = scalar("select count(*) from campaignsdesk.blog_search_queries "
                     "where zero_result and filed_at is null;")
    age = scalar("select coalesce(round(extract(epoch from "
                 "(now() - max(indexed_at))) / 60)::text, 'never') "
                 "from campaignsdesk.blog_search_index;")
    crawl_age = scalar("select coalesce(round(extract(epoch from "
                       "(now() - max(last_seen_at))) / 60)::text, 'never') "
                       "from campaignsdesk.blog_search_discovered;")
    unindexed = scalar(
        "select count(*) from campaignsdesk.blog_search_discovered d "
        "where d.title is not null and d.title <> '' and not exists "
        "(select 1 from campaignsdesk.blog_search_index i "
        " where i.url = d.url);")
    by_source = run("select source||'='||count(*) "
                    "from campaignsdesk.blog_search_index "
                    "group by source order by 1;")
    print(f"indexed={total} by_source={','.join(by_source) or 'none'} "
          f"per_blog={','.join(per) or 'none'} "
          f"queries_total/zero={queries} zero_unfiled={unfiled} "
          f"last_sync_age_min={age} last_crawl_age_min={crawl_age} "
          f"discovered_unindexed={unindexed}")


def fresh_check(max_age_min=720):
    """True iff the index exists and was synced within max_age_min.

    Every sync rewrites indexed_at on every row, so max(indexed_at)
    is the last sync time. An empty index is never fresh: with posts
    published, empty means sync never ran or broke.
    """
    run(DDL)
    row = scalar(
        "select count(*) || '|' || coalesce(round(extract(epoch from "
        "(now() - max(indexed_at))) / 60)::text, 'never') "
        "from campaignsdesk.blog_search_index;")
    total, age = row.split("|")
    ok = int(total) > 0 and age != "never" and int(age) <= max_age_min
    print(f"{'BLOG_SEARCH_FRESH_OK' if ok else 'BLOG_SEARCH_STALE'} "
          f"indexed={total} last_sync_age_min={age} "
          f"max_age_min={max_age_min}")
    return ok


def crawl_fresh_check(max_age_min=720):
    """True iff a crawl ran within max_age_min and no titled
    discovered post is still unindexed (promotion lagging).

    Every crawl rewrites last_seen_at on every discovered row it
    walks, so max(last_seen_at) is the last crawl time. The cadence
    (B57 piece 7) runs sync -> crawl-discover -> promote-discovered
    -> intake on the same 6-hourly alpha cron, so a stale crawl or a
    titled-but-unindexed post means that chain broke.
    """
    run(DDL)
    row = scalar(
        "select count(*) || '|' || coalesce(round(extract(epoch from "
        "(now() - max(last_seen_at))) / 60)::text, 'never') || '|' || "
        "count(*) filter (where title is not null and title <> '' "
        "and not exists (select 1 from "
        "campaignsdesk.blog_search_index i where i.url = "
        "blog_search_discovered.url)) "
        "from campaignsdesk.blog_search_discovered;")
    total, age, unindexed = row.split("|")
    ok = (int(total) > 0 and age != "never"
          and int(age) <= max_age_min and int(unindexed) == 0)
    print(f"{'BLOG_SEARCH_CRAWL_FRESH_OK' if ok else 'BLOG_SEARCH_CRAWL_STALE'} "
          f"discovered={total} last_crawl_age_min={age} "
          f"discovered_unindexed={unindexed} max_age_min={max_age_min}")
    return ok


MEASURE = """
with days as (
  select generate_series(current_date - (:'days'::int - 1),
                         current_date, interval '1 day')::date as day
),
searches as (
  select (searched_at at time zone 'America/Chicago')::date as day,
         count(*) as searches,
         count(*) filter (where zero_result) as zero
  from campaignsdesk.blog_search_queries
  where (searched_at at time zone 'America/Chicago')::date
        > current_date - :'days'::int
  group by 1
),
reach as (
  select day_date as day,
         max(value) filter (where platform='blog'
                            and metric='post_views_delta') as views_delta,
         max(value) filter (where platform='contacts'
                            and metric='captured') as contacts,
         max(value) filter (where platform='links'
                            and metric='clicks') as clicks,
         count(*) as reach_rows
  from successbrian_os.reach_daily_activity
  where day_date > current_date - :'days'::int
  group by 1
)
select d.day || '|' || coalesce(s.searches,0) || '|' ||
       coalesce(s.zero,0) || '|' ||
       coalesce(r.views_delta::text,'unmeasured') || '|' ||
       coalesce(r.contacts::text,'unmeasured') || '|' ||
       coalesce(r.clicks::text,'unmeasured') || '|' ||
       coalesce(r.reach_rows,0)
from days d
left join searches s on s.day = d.day
left join reach r on r.day = d.day
order by d.day;
"""


def measure(days=30, quiet=False):
    """Spec s5 measurement join: search signal beside reach, by day.

    Search counts are measured by this tool itself, so 0 is a real
    zero. Reach values come from reach_daily_activity; a day with no
    reach row is 'unmeasured', never reported as zero (missing data
    is not a zero). Returns totals for the selftest / QA probe.
    """
    run(DDL)
    rows = run(MEASURE, {"days": str(days)})
    total = zero = reach_days = 0
    lines = []
    for r in rows:
        day, searches, z, views, contacts, clicks, reach_rows = \
            r.split("|")
        total += int(searches)
        zero += int(z)
        reach_days += 1 if int(reach_rows) else 0
        rate = f"{int(z)/int(searches):.0%}" if int(searches) else "-"
        lines.append(f"{day} searches={searches} zero={z} "
                     f"zero_rate={rate} views_delta={views} "
                     f"contacts={contacts} clicks={clicks}")
    top = run(
        "select q||'='||n from ("
        "  select lower(btrim(query)) as q, count(*) as n "
        "  from campaignsdesk.blog_search_queries "
        "  where (searched_at at time zone 'America/Chicago')::date "
        "  > current_date - :'days'::int "
        "  group by 1) t order by n desc, q limit 5;",
        {"days": str(days)})
    rate = f"{zero/total:.0%}" if total else "-"
    if not quiet:
        for line in lines:
            print(line)
        print(f"BLOG_SEARCH_MEASURE_OK days={days} searches={total} "
              f"zero={zero} zero_rate={rate} "
              f"reach_measured_days={reach_days}/{days} "
              f"top_queries={','.join(top) or 'none'}")
    return {"searches": total, "zero": zero, "reach_days": reach_days,
            "top": top}


# --- crawler discovery (B57 piece 5, spec s2) ---------------------------
# Renditions only cover posts filed through CampaignsDesk. Posts that
# went straight onto a surface (Substack pieces, hand-posted Wix posts)
# never enter the index and are invisible to fleet search. The crawler
# walks each active blog publication's public feed/sitemap and records
# what is actually live; the gap report (discovered minus indexed) is
# the promotion queue for the next piece. Discovery never writes the
# search index itself.

def _clean(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html_mod.unescape(text)).strip()


def parse_feed(xml_text):
    """RSS items -> [{title, url}]; non-post links kept, caller filters."""
    root = ET.fromstring(xml_text)
    out = []
    for item in root.iter("item"):
        title = _clean(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        if link:
            out.append({"title": title or None, "url": link})
    return out


def parse_sitemap(xml_text):
    """Sitemap or sitemapindex -> (post_urls, child_sitemaps)."""
    root = ET.fromstring(xml_text)
    locs = [(e.text or "").strip() for e in root.iter()
            if e.tag.rsplit("}", 1)[-1] == "loc" and (e.text or "").strip()]
    if root.tag.rsplit("}", 1)[-1] == "sitemapindex":
        return [], locs
    return locs, []


def _fetch(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "SBOS-blog-search-crawler/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", "replace")


def discover_publication(ref, platform, base_url, fetch=_fetch):
    """Live post URLs for one publication: [{title, url, source}]."""
    base = base_url.rstrip("/")
    found = []
    if platform == "substack":
        for it in parse_feed(fetch(base + "/feed")):
            if "/p/" in it["url"]:
                found.append({**it, "source": "substack-feed"})
    elif platform == "wix_blog":
        posts, children = parse_sitemap(fetch(base + "/sitemap.xml"))
        for child in children:
            if "blog-posts" in child:
                sub, _ = parse_sitemap(fetch(child))
                posts += sub
        for url in posts:
            if "/post/" in url:
                slug = url.rstrip("/").rsplit("/", 1)[-1]
                found.append({"title": slug.replace("-", " ") or None,
                              "url": url, "source": "wix-sitemap"})
    # de-dupe by url, first title wins
    seen = {}
    for f in found:
        seen.setdefault(f["url"], f)
    return list(seen.values())


PROMOTE = """
insert into campaignsdesk.blog_search_index
  (rendition_id, publication_ref, publication_name, title, url,
   excerpt, audience, published_at, indexed_at, source)
select null, d.publication_ref, p.name, btrim(d.title), d.url,
       null, null, null, now(), 'crawl'
from campaignsdesk.blog_search_discovered d
join campaignsdesk.publications p on p.ref = d.publication_ref
where d.title is not null and btrim(d.title) <> ''
on conflict (url) do update set
  publication_ref = excluded.publication_ref,
  publication_name = excluded.publication_name,
  title = excluded.title, indexed_at = now()
where campaignsdesk.blog_search_index.source = 'crawl';
"""


def promote_discovered():
    """Discovered public posts -> index as source='crawl' rows.

    Only titled discoveries promote (an untitled URL stays in the
    gap report, never a blank search result). A URL already backed
    by a rendition is left untouched - the rendition row is the
    richer record. Idempotent: a second run promotes 0 new.
    """
    run(DDL)
    before = int(scalar(
        "select count(*) from campaignsdesk.blog_search_index "
        "where source = 'crawl';"))
    run(PROMOTE)
    after = int(scalar(
        "select count(*) from campaignsdesk.blog_search_index "
        "where source = 'crawl';"))
    remaining = int(scalar(
        "select count(*) from campaignsdesk.blog_search_discovered d "
        "where not exists (select 1 from "
        "  campaignsdesk.blog_search_index i where i.url = d.url);"))
    print(f"BLOG_SEARCH_PROMOTE_OK promoted_new={after - before} "
          f"crawl_indexed={after} unindexed_remaining={remaining}")
    return after - before, after, remaining


def prune_disappeared(ref, since, only_url=None):
    """Drop crawl rows for one publication not seen since `since`.

    Spec s2: a post that disappears from its blog leaves the index
    at the next crawl. Only ever called after a SUCCESSFUL walk of
    that publication, so a dead surface prunes nothing.
    """
    rows = run(
        "delete from campaignsdesk.blog_search_index i "
        "where i.source = 'crawl' and i.publication_ref = :'r' "
        "and (:'only' = '' or i.url = :'only') "
        "and not exists (select 1 from "
        "  campaignsdesk.blog_search_discovered d "
        "  where d.url = i.url and d.last_seen_at >= :'since'::timestamptz) "
        "returning i.url;",
        {"r": ref, "since": since, "only": only_url or ""})
    return len(rows)


def crawl_discover(fetch=_fetch):
    run(DDL)
    pubs = run(
        "select ref||'|'||platform||'|'||url from campaignsdesk.publications "
        "where status='active' and url is not null "
        "and platform in ('wix_blog','substack') order by ref;")
    totals = {"publications": 0, "discovered": 0, "unindexed": 0,
              "errors": 0, "pruned": 0}
    crawl_started = scalar("select now()::text;")
    for row in pubs:
        ref, platform, url = row.split("|", 2)
        totals["publications"] += 1
        try:
            found = discover_publication(ref, platform, url, fetch)
        except Exception as exc:  # one dead surface never stops the walk
            totals["errors"] += 1
            print(f"{ref} ERROR {type(exc).__name__}: {exc}")
            continue
        for f in found:
            run("insert into campaignsdesk.blog_search_discovered "
                "(url, publication_ref, title, source) "
                "values (:'u', :'r', nullif(:'t',''), :'s') "
                "on conflict (url) do update set "
                "publication_ref=excluded.publication_ref, "
                "title=coalesce(excluded.title, "
                "campaignsdesk.blog_search_discovered.title), "
                "source=excluded.source, last_seen_at=now();",
                {"u": f["url"], "r": ref, "t": f["title"] or "",
                 "s": f["source"]})
        totals["pruned"] += prune_disappeared(ref, crawl_started)
        gap = run(
            "select d.url from campaignsdesk.blog_search_discovered d "
            "where d.publication_ref=:'r' and not exists ("
            "  select 1 from campaignsdesk.blog_search_index i "
            "  where i.url=d.url) order by d.url;", {"r": ref})
        totals["discovered"] += len(found)
        totals["unindexed"] += len(gap)
        print(f"{ref} discovered={len(found)} unindexed={len(gap)}")
        for u in gap[:10]:
            print(f"  unindexed {u}")
    print(f"BLOG_SEARCH_CRAWL_OK publications={totals['publications']} "
          f"discovered={totals['discovered']} "
          f"unindexed={totals['unindexed']} pruned={totals['pruned']} "
          f"errors={totals['errors']}")
    return totals



DEFAULT_STORE = (Path.home() / "sbos-exchange" / "dashnex" /
                 "blog_search_store.sqlite")


def _store_path(path=None):
    return Path(path or os.environ.get("BLOG_SEARCH_DASHNEX_STORE")
                or DEFAULT_STORE)


def _index_rows():
    """Live index as store-shaped dicts (published-only by construction)."""
    run(DDL)
    raw = scalar(
        "select coalesce(json_agg(json_build_object("
        "'title', title, 'blog_ref', publication_ref, 'url', url,"
        "'excerpt', excerpt, 'topics', audience,"
        "'published_at', published_at) order by url), '[]'::json)::text "
        "from campaignsdesk.blog_search_index;")
    return json.loads(raw or "[]")


def export_dashnex_store(path=None):
    """Write the DashNex published-only SQLite store from the index.

    Atomic (tmp file + os.replace): a reader never sees a half store.
    topics carries the rendition audience tag - the one topic signal
    the registry holds; nothing is invented to fill it.
    """
    rows = _index_rows()
    dest = _store_path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(dest.parent), suffix=".tmp")
    os.close(fd)
    try:
        con = sqlite3.connect(tmp)
        try:
            con.executescript(
                "create table published_posts ("
                " title text not null, blog_ref text not null,"
                " url text primary key, excerpt text, topics text,"
                " published_at text);"
                "create table store_meta (key text primary key,"
                " value text);")
            con.executemany(
                "insert into published_posts values (?,?,?,?,?,?)",
                [(r["title"], r["blog_ref"], r["url"], r.get("excerpt"),
                  r.get("topics"), r.get("published_at")) for r in rows])
            con.executemany(
                "insert into store_meta values (?,?)",
                [("source", "campaignsdesk.blog_search_index"),
                 ("row_count", str(len(rows))),
                 ("exported_at", scalar("select now()::text;"))])
            con.commit()
        finally:
            con.close()
        os.replace(tmp, dest)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print(f"BLOG_SEARCH_DASHNEX_EXPORT_OK rows={len(rows)} store={dest}")
    return len(rows)


def reconcile_dashnex_store(path=None):
    """True iff the exported store exactly mirrors the live index."""
    dest = _store_path(path)
    if not dest.exists():
        print(f"BLOG_SEARCH_DASHNEX_DRIFT store_missing={dest}")
        return False
    live = {r["url"]: r for r in _index_rows()}
    con = sqlite3.connect(f"file:{dest}?mode=ro", uri=True)
    try:
        stored = {u: (t, b) for t, b, u in con.execute(
            "select title, blog_ref, url from published_posts")}
    finally:
        con.close()
    missing = sorted(set(live) - set(stored))
    extra = sorted(set(stored) - set(live))
    changed = sorted(u for u in set(live) & set(stored)
                     if stored[u] != (live[u]["title"],
                                      live[u]["blog_ref"]))
    ok = not (missing or extra or changed)
    print(f"{'BLOG_SEARCH_DASHNEX_RECONCILE_OK' if ok else 'BLOG_SEARCH_DASHNEX_DRIFT'} "
          f"live={len(live)} stored={len(stored)} "
          f"missing={len(missing)} extra={len(extra)} "
          f"changed={len(changed)} store={dest}")
    return ok



DEFAULT_FACE = (Path.home() / "sbos-exchange" / "dashnex" /
                "blog_search_face.html")


def _face_path(path=None):
    return Path(path or os.environ.get("BLOG_SEARCH_FACE")
                or DEFAULT_FACE)


def render_search_face(rows):
    """One self-contained central search page (spec s2/s3).

    Data is the published-only index rows embedded as JSON; the page
    searches client-side, filters by blog, and keeps ?q=&blog= in the
    URL so a filtered view is a stable shareable link. All row text is
    inserted via textContent, never innerHTML. This renders a prepared
    artifact - where it is published is a separate gated decision.
    """
    data = json.dumps(rows).replace("</", "<\\/")
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Search all blogs</title></head>
<body data-row-count="__COUNT__">
<h1>Search all blogs</h1>
<label>Search <input id="q" type="search" autocomplete="off"></label>
<label>Blog <select id="blog"><option value="">All blogs</option></select></label>
<p id="count"></p><ul id="results"></ul>
<script>
const POSTS = __DATA__;
const qEl = document.getElementById('q');
const blogEl = document.getElementById('blog');
const listEl = document.getElementById('results');
const countEl = document.getElementById('count');
[...new Set(POSTS.map(p => p.blog_ref))].sort().forEach(b => {
  const o = document.createElement('option'); o.value = b; o.textContent = b;
  blogEl.appendChild(o);
});
function render() {
  const q = qEl.value.trim().toLowerCase();
  const blog = blogEl.value;
  const hits = POSTS.filter(p => (!blog || p.blog_ref === blog) &&
    (!q || (p.title + ' ' + (p.excerpt || '') + ' ' + (p.topics || ''))
      .toLowerCase().includes(q)));
  listEl.replaceChildren(...hits.map(p => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = p.url; a.textContent = p.title;
    const meta = document.createElement('span');
    meta.textContent = ' \u2014 ' + p.blog_ref +
      (p.published_at ? ' \u00b7 ' + String(p.published_at).slice(0, 10) : '');
    li.append(a, meta);
    if (p.excerpt) { const ex = document.createElement('div');
      ex.textContent = p.excerpt; li.appendChild(ex); }
    return li;
  }));
  countEl.textContent = hits.length + ' of ' + POSTS.length + ' posts' +
    (hits.length === 0 ? ' \u2014 nothing found for that search yet.' : '');
  const params = new URLSearchParams();
  if (qEl.value) params.set('q', qEl.value);
  if (blog) params.set('blog', blog);
  history.replaceState(null, '', params.toString() ? '?' + params : location.pathname);
}
const init = new URLSearchParams(location.search);
qEl.value = init.get('q') || '';
blogEl.value = init.get('blog') || '';
qEl.addEventListener('input', render);
blogEl.addEventListener('change', render);
render();
</script></body></html>
""".replace("__COUNT__", str(len(rows))).replace("__DATA__", data)


def export_search_face(path=None):
    """Atomically write the search face from the live index."""
    rows = _index_rows()
    dest = _face_path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(dest.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(render_search_face(rows))
        os.replace(tmp, dest)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print(f"BLOG_SEARCH_FACE_EXPORT_OK rows={len(rows)} face={dest}")
    return len(rows)


def check_search_face(path=None):
    """True iff the exported face carries every live index URL."""
    dest = _face_path(path)
    if not dest.exists():
        print(f"BLOG_SEARCH_FACE_DRIFT face_missing={dest}")
        return False
    text = dest.read_text(encoding="utf-8")
    live = _index_rows()
    missing = [r["url"] for r in live if r["url"] not in text]
    marker = f'data-row-count="{len(live)}"' in text
    ok = not missing and marker
    print(f"{'BLOG_SEARCH_FACE_OK' if ok else 'BLOG_SEARCH_FACE_DRIFT'} "
          f"live={len(live)} missing={len(missing)} "
          f"count_marker={int(marker)} face={dest}")
    return ok


DEFAULT_BLOCKS_DIR = (Path.home() / "sbos-exchange" / "dashnex" /
                      "blocks")


def _blocks_dir(path=None):
    return Path(path or os.environ.get("BLOG_SEARCH_BLOCKS_DIR")
                or DEFAULT_BLOCKS_DIR)


def _block_slug(blog_ref):
    return re.sub(r"[^a-z0-9]+", "-", blog_ref.lower()).strip("-") \
        or "blog"


def _block_filename(blog_ref):
    return f"blog_search_block_{_block_slug(blog_ref)}.html"


def render_search_block(rows, blog_ref):
    """One embeddable surface block for a blog (spec s2).

    The block carries the whole published-only fleet index (the ONE
    index, spec s1) but defaults its filter to this blog; the reader
    can widen to all blogs with the toggle. Element ids are namespaced
    by blog slug so a block can sit on a page without colliding with
    the host. All row text is inserted via textContent, never
    innerHTML. Prepared artifact only - surfacing it on a live blog
    is a gated surface change (spec s6), never done here.
    """
    slug = _block_slug(blog_ref)
    data = json.dumps(rows).replace("</", "<\\/")
    return """<!-- sbos blog search block: __BLOG__ (prepared, not published) -->
<div class="sbos-blog-search" data-default-blog="__BLOG_ATTR__"
     data-row-count="__COUNT__">
<label>Search <input id="sbos-search-__SLUG__-q" type="search"
  autocomplete="off"></label>
<label><input id="sbos-search-__SLUG__-all" type="checkbox">
  Search all blogs</label>
<p id="sbos-search-__SLUG__-count"></p>
<ul id="sbos-search-__SLUG__-results"></ul>
</div>
<script>
(function () {
  var POSTS = __DATA__;
  var DEFAULT_BLOG = __BLOG_JSON__;
  var qEl = document.getElementById('sbos-search-__SLUG__-q');
  var allEl = document.getElementById('sbos-search-__SLUG__-all');
  var listEl = document.getElementById('sbos-search-__SLUG__-results');
  var countEl = document.getElementById('sbos-search-__SLUG__-count');
  function render() {
    var q = qEl.value.trim().toLowerCase();
    var hits = POSTS.filter(function (p) {
      return (allEl.checked || p.blog_ref === DEFAULT_BLOG) &&
        (!q || (p.title + ' ' + (p.excerpt || '') + ' ' +
          (p.topics || '')).toLowerCase().includes(q));
    });
    listEl.replaceChildren.apply(listEl, hits.map(function (p) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = p.url; a.textContent = p.title;
      var meta = document.createElement('span');
      meta.textContent = ' \u2014 ' + p.blog_ref +
        (p.published_at ? ' \u00b7 ' +
          String(p.published_at).slice(0, 10) : '');
      li.append(a, meta);
      if (p.excerpt) { var ex = document.createElement('div');
        ex.textContent = p.excerpt; li.appendChild(ex); }
      return li;
    }));
    countEl.textContent = hits.length + ' of ' + POSTS.length +
      ' posts' + (hits.length === 0 ?
        ' \u2014 nothing found for that search yet.' : '');
  }
  qEl.addEventListener('input', render);
  allEl.addEventListener('change', render);
  render();
})();
</script>
""".replace("__COUNT__", str(len(rows))) \
   .replace("__BLOG_ATTR__", html_mod.escape(blog_ref, quote=True)) \
   .replace("__BLOG_JSON__", json.dumps(blog_ref)) \
   .replace("__BLOG__", html_mod.escape(blog_ref)) \
   .replace("__SLUG__", slug) \
   .replace("__DATA__", data)


def export_search_blocks(path=None):
    """Atomically write one search block per blog in the live index.

    Stale block files (a blog that left the index) are pruned from
    the export dir, so the dir always mirrors the fleet exactly.
    """
    rows = _index_rows()
    blogs = sorted({r["blog_ref"] for r in rows})
    dest = _blocks_dir(path)
    dest.mkdir(parents=True, exist_ok=True)
    expected = {_block_filename(b) for b in blogs}
    for blog in blogs:
        target = dest / _block_filename(blog)
        fd, tmp = tempfile.mkstemp(dir=str(dest), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(render_search_block(rows, blog))
            os.replace(tmp, target)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
    pruned = 0
    for f in dest.glob("blog_search_block_*.html"):
        if f.name not in expected:
            f.unlink()
            pruned += 1
    print(f"BLOG_SEARCH_BLOCKS_EXPORT_OK blogs={len(blogs)} "
          f"rows={len(rows)} pruned={pruned} dir={dest}")
    return len(blogs)


def check_search_blocks(path=None):
    """True iff every live blog has a fresh block and none extra."""
    dest = _blocks_dir(path)
    rows = _index_rows()
    blogs = sorted({r["blog_ref"] for r in rows})
    expected = {_block_filename(b): b for b in blogs}
    present = ({f.name for f in dest.glob("blog_search_block_*.html")}
               if dest.exists() else set())
    missing_files = sorted(set(expected) - present)
    extra_files = sorted(present - set(expected))
    stale = []
    for name, blog in sorted(expected.items()):
        if name in missing_files:
            continue
        text = (dest / name).read_text(encoding="utf-8")
        if (any(r["url"] not in text for r in rows)
                or f'data-default-blog="{html_mod.escape(blog, quote=True)}"'
                   not in text
                or f'data-row-count="{len(rows)}"' not in text):
            stale.append(name)
    ok = not (missing_files or extra_files or stale)
    print(f"{'BLOG_SEARCH_BLOCKS_OK' if ok else 'BLOG_SEARCH_BLOCKS_DRIFT'} "
          f"blogs={len(blogs)} rows={len(rows)} "
          f"missing={len(missing_files)} extra={len(extra_files)} "
          f"stale={len(stale)} dir={dest}")
    return ok


def search(query, blog=None, limit=20, record=True):
    run(DDL)
    rows = run(
        "select publication_ref||'|'||title||'|'||url||'|'||"
        "round(ts_rank(search_vector, plainto_tsquery('english', :'q'))::numeric,4) "
        "from campaignsdesk.blog_search_index "
        "where search_vector @@ plainto_tsquery('english', :'q') "
        "and (:'blog' = '' or publication_ref = :'blog') "
        "order by ts_rank(search_vector, plainto_tsquery('english', :'q')) desc, "
        "published_at desc nulls last limit :'lim'::int;",
        {"q": query, "blog": blog or "", "lim": str(limit)})
    if record:
        run("insert into campaignsdesk.blog_search_queries "
            "(query, scope_ref, result_count, zero_result) "
            "values (:'q', nullif(:'blog',''), :'n'::int, :'n'::int = 0);",
            {"q": query, "blog": blog or "", "n": str(len(rows))})
    for r in rows:
        ref, title, url, rank = r.split("|", 3)
        print(f"[{ref}] {title}\n  {url} (rank {rank})")
    print(f"results={len(rows)}")
    return rows


def selftest():
    n = sync()
    published = int(scalar(
        "select count(*) from campaignsdesk.renditions r "
        "join campaignsdesk.content_items ci on ci.id = r.item_id "
        "join campaignsdesk.publish_log pl on pl.rendition_id = r.id "
        "where r.state='published' and ci.title is not null "
        "and pl.url is not null;"))
    crawl_rows = int(scalar(
        "select count(*) from campaignsdesk.blog_search_index "
        "where source = 'crawl';"))
    assert n == published + crawl_rows, (
        f"indexed {n} != published {published} + crawl {crawl_rows}")
    leaks = int(scalar(
        "select count(*) from campaignsdesk.blog_search_index i "
        "join campaignsdesk.renditions r on r.id = i.rendition_id "
        "where r.state <> 'published';"))
    assert leaks == 0, f"{leaks} non-published rows in index"
    # a word from a real indexed title must find that post
    word = scalar(
        "select w from campaignsdesk.blog_search_index i, "
        "unnest(regexp_split_to_array(lower(i.title), '[^a-z]+')) w "
        "where length(w) >= 5 order by length(w) desc, i.rendition_id "
        "limit 1;")
    hits = search(word, record=False)
    assert hits, f"title word {word!r} found nothing"
    # zero-result probe is recorded as aggregate intel, then cleaned up
    probe = "zzq-selftest-no-such-topic-zzq"
    assert not search(probe)
    recorded = int(scalar(
        "select count(*) from campaignsdesk.blog_search_queries "
        "where query = :'q' and zero_result;", {"q": probe}))
    assert recorded >= 1, "zero-result probe not recorded"
    filed, marked = intake_zero_results()
    assert filed >= 1 and marked >= 1, "intake filed nothing for probe"
    idea = scalar(
        "select id from campaignsdesk.article_ideas "
        "where origin = 'search-gap' and evidence->>'query_norm' = :'q';",
        {"q": probe})
    assert idea, "search-gap idea not created for probe"
    filed2, marked2 = intake_zero_results()
    assert filed2 == 0 and marked2 == 0, "intake not idempotent"
    run("delete from campaignsdesk.blog_search_queries where query = :'q';",
        {"q": probe})
    run("delete from campaignsdesk.article_ideas where id = :'i'::int;",
        {"i": idea})
    # promotion probe (piece 6): a titled discovery enters the index
    # as a crawl row, is findable, survives sync, promotes 0 on rerun,
    # and leaves via prune once it stops being seen; then clean up
    probe_url = "https://example.invalid/p/zzq-promote-probe"
    run("insert into campaignsdesk.blog_search_discovered "
        "(url, publication_ref, title, source) values "
        "(:'u', 'substack', 'Zzqpromote Probe Post', 'selftest') "
        "on conflict (url) do update set title = excluded.title, "
        "last_seen_at = now();", {"u": probe_url})
    new1, _, _ = promote_discovered()
    assert new1 >= 1, f"probe promotion new={new1}"
    assert search("zzqpromote", record=False), "promoted post not found"
    new2, _, _ = promote_discovered()
    assert new2 == 0, "promotion not idempotent"
    assert sync() == n + new1, "sync dropped a crawl row"
    run("update campaignsdesk.blog_search_discovered "
        "set last_seen_at = now() - interval '1 day' where url = :'u';",
        {"u": probe_url})
    assert prune_disappeared(
        "substack", scalar("select now()::text;"),
        only_url=probe_url) == 1
    assert not search("zzqpromote", record=False), "pruned post still found"
    run("delete from campaignsdesk.blog_search_discovered "
        "where url = :'u';", {"u": probe_url})
    # idempotent re-sync (probe pruned; any other newly promoted
    # live discoveries from the probe step legitimately stay)
    assert sync() == n + new1 - 1, "re-sync changed the count"
    # freshness: just-synced index is fresh; an impossible age cap
    # must report stale (the cadence-broke detector)
    assert fresh_check(), "just-synced index not fresh"
    assert not fresh_check(max_age_min=-1), "stale probe passed"
    # crawl freshness: the probe crawl above just ran, so it is
    # fresh; an impossible age cap must report stale
    assert crawl_fresh_check(), "just-crawled discoveries not fresh"
    assert not crawl_fresh_check(max_age_min=-1), "crawl stale probe passed"
    # measurement join: two probe searches move the totals by exactly
    # 2 searches / 1 zero, then clean up (spec s5)
    before = measure(days=30, quiet=True)
    run("insert into campaignsdesk.blog_search_queries "
        "(query, result_count, zero_result) values "
        "('zzq-measure-probe-zzq', 3, false), "
        "('zzq-measure-probe-zzq', 0, true);")
    during = measure(days=30, quiet=True)
    assert during["searches"] == before["searches"] + 2, during
    assert during["zero"] == before["zero"] + 1, during
    run("delete from campaignsdesk.blog_search_queries "
        "where query = 'zzq-measure-probe-zzq';")
    assert measure(days=30, quiet=True)["searches"] == before["searches"]
    # crawler parsers (piece 5): feed + sitemap fixtures, no network
    feed = parse_feed(
        "<rss><channel><item><title>Hello &amp; World</title>"
        "<link>https://x.substack.com/p/hello</link></item>"
        "<item><title>About</title>"
        "<link>https://x.substack.com/about</link></item>"
        "</channel></rss>")
    assert feed[0] == {"title": "Hello & World",
                       "url": "https://x.substack.com/p/hello"}, feed
    posts, children = parse_sitemap(
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/'
        'sitemap/0.9"><sitemap><loc>https://x/blog-posts-sitemap.xml'
        "</loc></sitemap></sitemapindex>")
    assert posts == [] and children == [
        "https://x/blog-posts-sitemap.xml"], (posts, children)
    fake = {
        "https://x.substack.com/feed":
            "<rss><channel><item><title>P1</title>"
            "<link>https://x.substack.com/p/p1</link></item>"
            "<item><title>About</title>"
            "<link>https://x.substack.com/about</link></item>"
            "</channel></rss>",
        "https://w.example/sitemap.xml":
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/'
            'sitemap/0.9"><sitemap><loc>https://w.example/'
            "blog-posts-sitemap.xml</loc></sitemap><sitemap><loc>"
            "https://w.example/pages-sitemap.xml</loc></sitemap>"
            "</sitemapindex>",
        "https://w.example/blog-posts-sitemap.xml":
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/'
            '0.9"><url><loc>https://w.example/post/first-post</loc>'
            "</url><url><loc>https://w.example/blog</loc></url>"
            "</urlset>",
    }
    sub = discover_publication("substack", "substack",
                               "https://x.substack.com", fake.__getitem__)
    assert [d["url"] for d in sub] == ["https://x.substack.com/p/p1"], sub
    wix = discover_publication("wix-x", "wix_blog",
                               "https://w.example", fake.__getitem__)
    assert [d["url"] for d in wix] == [
        "https://w.example/post/first-post"], wix
    assert wix[0]["title"] == "first post", wix
    # DashNex store (piece 8): export mirrors the index exactly,
    # reconcile is green, and a tampered store (one row deleted, one
    # fake draft row inserted) is caught as drift; temp file only
    with tempfile.TemporaryDirectory() as td:
        store = str(Path(td) / "store.sqlite")
        assert export_dashnex_store(store) == len(_index_rows())
        assert reconcile_dashnex_store(store), "fresh store drifted"
        con = sqlite3.connect(store)
        con.execute("delete from published_posts where url = "
                    "(select url from published_posts limit 1)")
        con.execute("insert into published_posts values "
                    "('Zzq Draft', 'substack', "
                    "'https://example.invalid/draft', null, null, null)")
        con.commit()
        con.close()
        assert not reconcile_dashnex_store(store), "tamper not caught"
    # Search face (piece 9): export carries every live URL, the drift
    # check is green, and removing one URL is caught; temp file only
    with tempfile.TemporaryDirectory() as td:
        face = str(Path(td) / "face.html")
        assert export_search_face(face) == len(_index_rows())
        assert check_search_face(face), "fresh face drifted"
        rows = _index_rows()
        if rows:
            text = Path(face).read_text(encoding="utf-8")
            Path(face).write_text(
                text.replace(rows[0]["url"], "https://example.invalid/x"),
                encoding="utf-8")
            assert not check_search_face(face), "face tamper not caught"
    # Surface blocks (piece 10): one block per live blog, each
    # carrying the fleet index with its own default filter; the
    # drift check is green, a removed URL and a stray extra block
    # file are both caught; temp dir only
    with tempfile.TemporaryDirectory() as td:
        rows = _index_rows()
        blogs = sorted({r["blog_ref"] for r in rows})
        assert export_search_blocks(td) == len(blogs)
        assert check_search_blocks(td), "fresh blocks drifted"
        for blog in blogs:
            text = (Path(td) / _block_filename(blog)).read_text(
                encoding="utf-8")
            assert f'data-default-blog="{blog}"' in text, blog
            assert all(r["url"] in text for r in rows), blog
        if rows and blogs:
            victim = Path(td) / _block_filename(blogs[0])
            victim.write_text(
                victim.read_text(encoding="utf-8").replace(
                    rows[0]["url"], "https://example.invalid/x"),
                encoding="utf-8")
            assert not check_search_blocks(td), \
                "block tamper not caught"
            assert export_search_blocks(td) == len(blogs)
            (Path(td) / "blog_search_block_zzq-stray.html").write_text(
                "stray", encoding="utf-8")
            assert not check_search_blocks(td), \
                "stray block not caught"
            assert export_search_blocks(td) == len(blogs)
            assert check_search_blocks(td), "prune did not heal"
    print(f"BLOG_SEARCH_OK indexed={n} published={published} leaks=0 "
          f"title_word={word} hits={len(hits)} zero_result_recorded=1 "
          f"intake_filed=1 intake_idempotent=1 measure_join=1 "
          f"crawl_parse=1 promote_ok=1 prune_ok=1 crawl_fresh=1 "
          "dashnex_store=1 search_face=1 search_blocks=1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--intake-zero-results", action="store_true")
    ap.add_argument("--fresh-check", action="store_true")
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--crawl-discover", action="store_true")
    ap.add_argument("--promote-discovered", action="store_true")
    ap.add_argument("--crawl-fresh-check", action="store_true")
    ap.add_argument("--export-dashnex-store", action="store_true")
    ap.add_argument("--dashnex-reconcile", action="store_true")
    ap.add_argument("--export-search-face", action="store_true")
    ap.add_argument("--search-face-check", action="store_true")
    ap.add_argument("--export-search-blocks", action="store_true")
    ap.add_argument("--search-blocks-check", action="store_true")
    ap.add_argument("--store")
    ap.add_argument("--face")
    ap.add_argument("--blocks-dir")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--max-age-min", type=int, default=720)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--blog")
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--no-record", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.init:
        init()
    elif a.sync:
        sync()
    elif a.status:
        status()
    elif a.intake_zero_results:
        intake_zero_results()
    elif a.measure:
        measure(a.days)
    elif a.crawl_discover:
        crawl_discover()
    elif a.promote_discovered:
        promote_discovered()
    elif a.fresh_check:
        return 0 if fresh_check(a.max_age_min) else 1
    elif a.crawl_fresh_check:
        return 0 if crawl_fresh_check(a.max_age_min) else 1
    elif a.export_dashnex_store:
        export_dashnex_store(a.store)
    elif a.dashnex_reconcile:
        return 0 if reconcile_dashnex_store(a.store) else 1
    elif a.export_search_face:
        export_search_face(a.face)
    elif a.search_face_check:
        return 0 if check_search_face(a.face) else 1
    elif a.export_search_blocks:
        export_search_blocks(a.blocks_dir)
    elif a.search_blocks_check:
        return 0 if check_search_blocks(a.blocks_dir) else 1
    elif a.cmd == "search":
        search(a.query, a.blog, a.limit, record=not a.no_record)
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
