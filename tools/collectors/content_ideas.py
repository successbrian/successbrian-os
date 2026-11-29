#!/usr/bin/env python3
"""content_ideas — pull content ideas into their own store.

PURPOSE (Brian's build order, 2026-11-02: "build code that pulls this
and writes it to postgresql, anythingllm"; storage rule same day:
"write these somewhere, don't bury our clerk"): pull posts from the
evidenced Reddit communities (r/LocalLLaMA, r/homelab) via their RSS
feeds and store them as CONTENT IDEAS in the dedicated PostgreSQL
table successbrian_os.content_ideas (migration
2026-11-02_content_ideas.sql), then embed a readable digest edition
into the AI Builders blog AnythingLLM workspace (the blog these ideas
feed; replace-prior-edition via allm_embed, per R32).

Content ideas are NOT leads (Brian, 2026-11-02: "reddit gave us
content ideas, but not leads") and are NEVER filed item-by-item into
atlas.scattered_captures — that queue is the clerk's, and this stream
would bury it. The clerk sees digests at most.

Reddit RSS ends 2026-11-13 (Reddit announcement 2026-09-30: "If you
use RSS for feeds outside of a community you moderate, there is no
replacement"). After that date the fetches fail; the script reports
the closed door and exits non-zero, it does not retry-hammer.

CALLED BY: flock'd cron every 6 hours through the RSS window ->
~/logs/content-ideas.log. Nothing here sends, posts, or publishes.
Dedupe: UNIQUE (source, external_id) in the table itself; a re-seen
post bumps last_seen/seen_count instead of duplicating.
"""
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))         # tools/ (sbos_common)
sys.path.insert(0, os.path.join(HERE, "..", "atlas"))  # allm_embed
import sbos_common  # noqa: E402

SOURCE = "reddit"
COMMUNITIES = ["LocalLLaMA", "homelab"]
FEEDS = ["hot", "new"]
LIMIT = 50
UA = "successbrian-os content-ideas collector (personal, low volume)"
WORKSPACE = "ai-builders-blog"
DIGEST_NAME = "content-ideas-digest.md"
BODY_CAP = 4000
ATOM = "{http://www.w3.org/2005/Atom}"
QUESTION_STARTS = ("how", "what", "why", "which", "best", "is", "are",
                   "do", "does", "can", "should", "anyone", "has")


def fetch(url, tries=3):
    """GET with 60s backoff retries on 429. Raises on final failure.

    Reddit has throttled RSS to roughly 1 req/min per IP since
    Jun 2025 (free-intel report, 2026-11-01); the first live run
    (2026-11-02) confirmed it — both /new feeds 429'd behind the
    /hot fetches at 3s spacing. Politeness is the fix, not force."""
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt + 1 < tries:
                time.sleep(60)
                continue
            raise


def strip_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_feed(xml_text, community, feed):
    """Atom XML -> list of idea dicts."""
    root = ET.fromstring(xml_text)
    out = []
    for entry in root.iter(ATOM + "entry"):
        def txt(tag):
            el = entry.find(ATOM + tag)
            return (el.text or "").strip() if el is not None else ""
        author_el = entry.find(ATOM + "author/" + ATOM + "name")
        author = (author_el.text or "").strip() if author_el is not None else ""
        author = author.replace("/u/", "")
        url = ""
        for link in entry.iter(ATOM + "link"):
            if link.get("rel") in (None, "alternate"):
                url = link.get("href") or ""
                break
        content_el = entry.find(ATOM + "content")
        body = strip_html(content_el.text if content_el is not None else "")
        published = txt("published") or txt("updated")
        out.append({
            "source": SOURCE,
            "community": community,
            "feed": feed,
            "external_id": txt("id") or url,
            "title": txt("title"),
            "body": body[:BODY_CAP],
            "author": author,
            "url": url,
            "published_at": published or None,
        })
    return out


def store(conn, ideas):
    """Insert new ideas; bump re-seen ones. Returns (new, reseen)."""
    new = reseen = 0
    with conn.cursor() as cur:
        for idea in ideas:
            cur.execute(
                "SELECT 1 FROM successbrian_os.content_ideas "
                "WHERE source=%s AND external_id=%s",
                (idea["source"], idea["external_id"]))
            exists = cur.fetchone() is not None
            cur.execute(
                "INSERT INTO successbrian_os.content_ideas "
                "(source, community, feed, external_id, title, body, "
                " author, url, published_at, raw) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                "ON CONFLICT (source, external_id) DO UPDATE SET "
                " last_seen=now(), "
                " seen_count=successbrian_os.content_ideas.seen_count+1, "
                " feed=EXCLUDED.feed",
                (idea["source"], idea["community"], idea["feed"],
                 idea["external_id"], idea["title"], idea["body"],
                 idea["author"], idea["url"], idea["published_at"],
                 json.dumps(idea)))
            if exists:
                reseen += 1
            else:
                new += 1
    conn.commit()
    return new, reseen


def is_question(title):
    t = title.strip().lower()
    return t.endswith("?") or t.startswith(QUESTION_STARTS)


def build_digest(conn):
    """Readable digest edition for AnythingLLM, from the PG store."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT community, count(*), count(*) FILTER "
            "(WHERE status='new') FROM successbrian_os.content_ideas "
            "GROUP BY community ORDER BY community")
        totals = cur.fetchall()
        cur.execute(
            "SELECT community, title, author, url, published_at "
            "FROM successbrian_os.content_ideas "
            "ORDER BY first_seen DESC, published_at DESC LIMIT 60")
        rows = cur.fetchall()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = ["# Content Ideas — Reddit baseline digest", "",
             "Latest pull: %s. Store of record: PostgreSQL "
             "successbrian_os.content_ideas (this document is the "
             "readable edition, replaced on each pull)." % now, "",
             "Source: Reddit RSS from r/LocalLLaMA and r/homelab — "
             "the audience the AI Builders blog serves. These are "
             "CONTENT IDEAS, not leads (Brian, 2026-11-02): audience "
             "questions, tool/model naming, themes and mood, in the "
             "audience's own words. Reddit RSS ends 2026-11-13; this "
             "baseline cannot be backfilled after that date.", ""]
    lines.append("## Totals")
    for community, total, new in totals:
        lines.append("- r/%s: %d stored, %d new" % (community, total, new))
    questions = [r for r in rows if is_question(r[1])]
    if questions:
        lines += ["", "## Questions the audience is asking"]
        for community, title, author, url, _pub in questions[:25]:
            lines.append("- [r/%s] [%s](%s)" % (community, title, url))
    lines += ["", "## Latest ideas by community"]
    for community in COMMUNITIES:
        lines.append("")
        lines.append("### r/%s" % community)
        for c, title, author, url, pub in rows:
            if c != community:
                continue
            when = pub.strftime("%Y-%m-%d") if pub else "?"
            lines.append("- [%s](%s) — u/%s, %s" % (title, url, author, when))
    lines.append("")
    return "\n".join(lines)


def pull(conn, do_embed=True):
    fetched = new = reseen = 0
    failures = []
    per_community = {}
    for community in COMMUNITIES:
        c_new = c_seen = 0
        for feed in FEEDS:
            url = ("https://www.reddit.com/r/%s/%s.rss?limit=%d"
                   % (community, feed, LIMIT))
            try:
                ideas = parse_feed(fetch(url), community, feed)
            except Exception as e:  # one feed down != whole run down
                failures.append("%s/%s: %s" % (community, feed, e))
                continue
            fetched += len(ideas)
            n, s = store(conn, ideas)
            c_new += n
            c_seen += s
            time.sleep(65)  # ~1 req/min/IP: Reddit's RSS throttle
        per_community[community] = (c_new, c_seen)
        new += c_new
        reseen += c_seen
    embed_note = "embed skipped"
    if do_embed and fetched:
        try:
            import allm_embed
            loc = allm_embed.embed_latest(
                WORKSPACE, DIGEST_NAME, build_digest(conn))
            embed_note = "digest embedded: %s" % loc
        except Exception as e:
            embed_note = "EMBED-FAIL (PG store is unaffected): %s" % e
    detail = ", ".join("r/%s +%d new / %d re-seen" % (c, n, s)
                       for c, (n, s) in sorted(per_community.items()))
    print("content_ideas: fetched %d, new %d, re-seen %d (%s); %s"
          % (fetched, new, reseen, detail, embed_note))
    for f in failures:
        print("content_ideas: FEED-FAIL %s" % f)
    if fetched == 0 and failures:
        print("content_ideas: ALL FEEDS FAILED — if this is on/after "
              "2026-11-13, the RSS door has closed as announced.")
        return 1
    return 0


# --- Stage 2: builds selection (Brian, 2026-11-03: capture the builds
# that are "truly good and relatable"). Word rules with reasons in
# words — the clerk pattern, no numeric scores. Relatable = the
# audience's world: used/old/repurposed hardware, home scale, advice
# asked or given. Flex = datacenter/new-flagship showpieces.
BUILD_WORDS = ("build", "building", "built", "rig", "rack", "racking",
               "workstation", "server build", "new server", "my server")
RELATABLE_TERMS = ("old", "used", "refurb", "secondhand", "second-hand",
                   "ebay", "marketplace", "budget", "repurpos", "pile of",
                   "garage", "my first", "first time", "first build",
                   "xeon", "ddr3", "ddr4", "v100", "m40", "p40", "3060",
                   "3070", "3080", "3090", "optiplex", "dl380", "r720",
                   "r730", "z840", "laptop", "mini pc", "sff", "homelab",
                   "home lab", "advice", "help", "planning", "best way",
                   "worth it")
GOOD_TERMS = ("benchmark", "tok/s", "specs", "watt", "nvme")
HW_TERMS = ("xeon", "ryzen", "epyc", "threadripper", "v100", "m40",
            "p40", "3060", "3070", "3080", "3090", "4090", "5090",
            "radeon", "gpu", "ddr3", "ddr4", "ddr5", "nvme", "psu")
FLEX_TERMS = ("gb300", "gb200", "b200", "h100", "h200", "datacenter",
              "data center", "enterprise", "sponsored", "giveaway",
              "dgx", "infiniband", "mi300")


def _hits(text, terms):
    return [t for t in terms if t in text]


def classify_build(title, body):
    """-> (is_build, verdict, reason). Verdicts: relatable (selected),
    relatable_thin, flex, good_not_relatable, plain_build, not_build."""
    text = (title + " " + (body or "")).lower()
    title_l = title.lower()
    # Word boundaries: "Builders got weights down" is people building
    # software, not a hardware build (false positive, first live run).
    build_hits = [w for w in BUILD_WORDS
                  if re.search(r"\b%s\b" % re.escape(w), title_l)]
    if not build_hits:
        return False, "not_build", "no build word in title"
    rel = _hits(text, RELATABLE_TERMS)
    if "?" in title:
        rel.append("asks a question")
    price = re.search(r"\$\s?(\d{2,5})", text)
    if price and int(price.group(1)) <= 2000:
        rel.append("price $%s mentioned" % price.group(1))
    hw = _hits(text, HW_TERMS)
    gb = re.findall(r"\d+\s?gb", text)
    good = _hits(text, GOOD_TERMS)
    if len(hw) >= 2:
        good.append("%d hardware terms" % len(hw))
    if gb:
        good.append("sizes in GB")
    if price:
        good.append("price mentioned")
    if len(body or "") >= 400:
        good.append("detailed post text")
    flex = _hits(text, FLEX_TERMS)
    reason = ("build word '%s'; relatable: %s; good: %s; flex: %s"
              % (build_hits[0], ", ".join(rel) or "none",
                 ", ".join(good) or "none", ", ".join(flex) or "none"))
    if flex and not rel:
        return True, "flex", reason
    if rel and good:
        return True, "relatable", reason
    if rel:
        return True, "relatable_thin", reason
    if good:
        return True, "good_not_relatable", reason
    return True, "plain_build", reason


def classify_all(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT id, title, body FROM "
                    "successbrian_os.content_ideas")
        rows = cur.fetchall()
        counts = {}
        for idea_id, title, body in rows:
            is_b, verdict, reason = classify_build(title, body)
            counts[verdict] = counts.get(verdict, 0) + 1
            cur.execute("UPDATE successbrian_os.content_ideas SET "
                        "is_build=%s, build_verdict=%s, build_reason=%s "
                        "WHERE id=%s", (is_b, verdict, reason, idea_id))
    conn.commit()
    print("content_ideas builds: classified %d (%s)"
          % (len(rows), ", ".join("%s %d" % (k, counts[k])
                                  for k in sorted(counts))))
    return counts


def parse_entries(xml_text):
    root = ET.fromstring(xml_text)
    out = []
    for entry in root.iter(ATOM + "entry"):
        def txt(tag):
            el = entry.find(ATOM + tag)
            return (el.text or "").strip() if el is not None else ""
        author_el = entry.find(ATOM + "author/" + ATOM + "name")
        author = (author_el.text or "").strip() if author_el is not None else ""
        content_el = entry.find(ATOM + "content")
        out.append({
            "external_id": txt("id"),
            "author": author.replace("/u/", ""),
            "published_at": txt("published") or txt("updated") or None,
            "body": strip_html(
                content_el.text if content_el is not None else ""),
        })
    return out


def deep_read_builds(conn, limit=8):
    """Fetch per-post .rss (post + comments) for selected builds.
    The parts lists live in the comments; RSS carries them until
    2026-11-13. One request per build at Reddit's ~1/min pace."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, url FROM successbrian_os.content_ideas "
            "WHERE build_verdict='relatable' AND deep_read_at IS NULL "
            "ORDER BY first_seen DESC LIMIT %s", (limit,))
        targets = cur.fetchall()
    done = failed = comments_total = 0
    for idea_id, url in targets:
        try:
            entries = parse_entries(fetch(url.rstrip("/") + "/.rss?limit=100"))
        except Exception as e:
            print("content_ideas builds: DEEP-FAIL idea %d: %s" % (idea_id, e))
            failed += 1
            continue
        got = 0
        with conn.cursor() as cur:
            for e in entries:
                if e["external_id"].startswith("t3_"):
                    if e["body"]:
                        cur.execute(
                            "UPDATE successbrian_os.content_ideas "
                            "SET body=%s WHERE id=%s AND "
                            "length(body) < %s",
                            (e["body"][:BODY_CAP], idea_id,
                             len(e["body"][:BODY_CAP])))
                    continue
                cur.execute(
                    "INSERT INTO successbrian_os.content_idea_comments "
                    "(idea_id, external_id, author, body, published_at) "
                    "VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                    (idea_id, e["external_id"], e["author"],
                     e["body"][:BODY_CAP], e["published_at"]))
                got += cur.rowcount
            cur.execute("UPDATE successbrian_os.content_ideas SET "
                        "deep_read_at=now() WHERE id=%s", (idea_id,))
        conn.commit()
        done += 1
        comments_total += got
        print("content_ideas builds: deep-read idea %d -> %d comments"
              % (idea_id, got))
        time.sleep(65)  # same ~1 req/min/IP Reddit RSS throttle
    print("content_ideas builds: deep-read %d, failed %d, %d comments "
          "stored" % (done, failed, comments_total))
    return 0 if done or not targets else 1


SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
 <entry>
  <id>t3_selftest1</id><title>Best small model for a local assistant?</title>
  <author><name>/u/tester</name></author>
  <published>2026-11-02T20:00:00+00:00</published>
  <link rel="alternate" href="https://www.reddit.com/r/LocalLLaMA/comments/selftest1/"/>
  <content type="html">&lt;p&gt;hello &lt;b&gt;world&lt;/b&gt;&lt;/p&gt;</content>
 </entry>
</feed>"""


def selftest(conn):
    ideas = parse_feed(SAMPLE, "LocalLLaMA", "hot")
    assert len(ideas) == 1, ideas
    i = ideas[0]
    assert i["external_id"] == "t3_selftest1" and i["author"] == "tester", i
    assert i["body"] == "hello world", i["body"]
    assert is_question(i["title"])
    i["source"] = "selftest"
    n, s = store(conn, [i])
    assert (n, s) == (1, 0), (n, s)
    n, s = store(conn, [i])
    assert (n, s) == (0, 1), (n, s)
    with conn.cursor() as cur:
        cur.execute("DELETE FROM successbrian_os.content_ideas "
                    "WHERE source='selftest'")
    conn.commit()
    b, v, _r = classify_build(
        "17x RTX 3060 and a pile of old Xeon boards: what's the best "
        "way to use them for local LLM agents? Planning a 7-GPU "
        "Z9PE-D8 WS build (benchmarks inside)", "")
    assert b and v == "relatable", (b, v, _r)
    b, v, _r = classify_build("My 8x H100 datacenter build is done", "")
    assert b and v == "flex", (b, v, _r)
    b, v, _r = classify_build("Testing a GB300 tomorrow - what to run?", "")
    assert not b and v == "not_build", (b, v, _r)
    print("selftest: parse + dedupe + delete + classify PASS")
    return 0


def main(argv):
    conn = sbos_common.connect()
    try:
        if len(argv) > 1 and argv[1] == "selftest":
            return selftest(conn)
        if len(argv) > 1 and argv[1] == "builds":
            classify_all(conn)
            limit = int(argv[2]) if len(argv) > 2 else 8
            return deep_read_builds(conn, limit)
        return pull(conn, do_embed="--no-embed" not in argv)
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
