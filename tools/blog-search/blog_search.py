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
  blog_search.py search QUERY [--blog REF] [--limit N] [--no-record]
  blog_search.py --selftest
"""
import argparse
import subprocess
import sys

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
"""

SYNC = """
insert into campaignsdesk.blog_search_index
  (rendition_id, publication_ref, publication_name, title, url,
   excerpt, audience, published_at, indexed_at)
select r.id, p.ref, p.name, ci.title, pl.url, ci.thesis, r.audience,
       pl.published_at, now()
from campaignsdesk.renditions r
join campaignsdesk.publications p on p.id = r.publication_id
join campaignsdesk.content_items ci on ci.id = r.item_id
join campaignsdesk.publish_log pl on pl.rendition_id = r.id
where r.state = 'published' and ci.title is not null and pl.url is not null
on conflict (rendition_id) do update set
  publication_ref = excluded.publication_ref,
  publication_name = excluded.publication_name,
  title = excluded.title, url = excluded.url,
  excerpt = excluded.excerpt, audience = excluded.audience,
  published_at = excluded.published_at, indexed_at = now();
delete from campaignsdesk.blog_search_index i
where not exists (
  select 1 from campaignsdesk.renditions r
  join campaignsdesk.publish_log pl on pl.rendition_id = r.id
  where r.id = i.rendition_id and r.state = 'published'
    and pl.url is not null);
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


def status():
    run(DDL)
    total = scalar("select count(*) from campaignsdesk.blog_search_index;")
    per = run("select publication_ref||'='||count(*) "
              "from campaignsdesk.blog_search_index "
              "group by publication_ref order by 1;")
    queries = scalar("select count(*)||'/'||count(*) filter (where zero_result) "
                     "from campaignsdesk.blog_search_queries;")
    print(f"indexed={total} per_blog={','.join(per) or 'none'} "
          f"queries_total/zero={queries}")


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
    assert n == published, f"indexed {n} != published {published}"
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
    run("delete from campaignsdesk.blog_search_queries where query = :'q';",
        {"q": probe})
    # idempotent re-sync
    assert sync() == n, "re-sync changed the count"
    print(f"BLOG_SEARCH_OK indexed={n} published={published} leaks=0 "
          f"title_word={word} hits={len(hits)} zero_result_recorded=1")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--status", action="store_true")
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
    elif a.cmd == "search":
        search(a.query, a.blog, a.limit, record=not a.no_record)
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
