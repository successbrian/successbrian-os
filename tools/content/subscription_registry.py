#!/usr/bin/env python3
"""subscription_registry.py - B56 piece 4 (content-system s2b, part 1).

Spec CONTENT_SYSTEM_SPEC.md addendum B3 (Brian, 2026-11-28): a unified
subscription registry - per-person x per-surface subscription state
across Substack, systeme.io, and others, "so that we still go get the
important things out to everyone" without duplicates or misses.

This piece is the foundation only: the table
(successbrian_os.subscription_registry, see subscription_registry.sql)
plus the read/write door. It does NOT import any surface's list -
per-surface export routes are verified in later s2b pieces, never
assumed here. Until an import lands, the census honestly reads zero.

- --census: surfaces (successbrian_os.audience_channels) with registry
  counts per status; surfaces with no rows read 0, never hidden.
- --record EMAIL --surface SLUG [--status subscribed|unsubscribed]
  [--source SRC]: upsert one person x surface row. Person key is the
  normalized email (lowercase, trimmed) - the join key every surface
  list carries. Surface must exist in audience_channels.
- --check EMAIL: every surface row for that person (routing read).
- --selftest: normalization probes + live invariants; writes one
  probe row (source=selftest) and deletes it again.

Usage: subscription_registry.py [--census] [--json]
       subscription_registry.py --record EMAIL --surface SLUG
           [--status STATUS] [--source SRC]
       subscription_registry.py --check EMAIL
       subscription_registry.py --selftest
"""
import json
import re
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At", "-v", "ON_ERROR_STOP=1"]
STATUSES = ("subscribed", "unsubscribed", "unknown")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_person(email):
    return (email or "").strip().lower()


def run(sql, params=()):
    # Values go through psql variables (:'name' quoting), never string
    # interpolation into SQL.
    cmd = list(DB)
    for i, p in enumerate(params):
        cmd += ["-v", "p%d=%s" % (i, p)]
    # SQL on stdin: psql variable interpolation (:'p0') does not run
    # for -c commands, only for stdin/file input.
    out = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def census():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'surface', c.slug, 'kind', c.kind, 'is_focus', c.is_focus,"
        "'subscribed', coalesce(r.subscribed,0),"
        "'unsubscribed', coalesce(r.unsubscribed,0),"
        "'unknown', coalesce(r.unknown,0),"
        "'people', coalesce(r.people,0)) order by c.slug), '[]') "
        "from successbrian_os.audience_channels c "
        "left join (select surface,"
        " count(*) filter (where status='subscribed') as subscribed,"
        " count(*) filter (where status='unsubscribed') as unsubscribed,"
        " count(*) filter (where status='unknown') as unknown,"
        " count(distinct person_key) as people"
        " from successbrian_os.subscription_registry group by surface) r"
        " on r.surface = c.slug")
    surfaces = json.loads(rows[0]) if rows else []
    total = run("select count(distinct person_key) || '|' || count(*) "
                "from successbrian_os.subscription_registry")
    people, records = (total[0].split("|") + ["0", "0"])[:2] if total \
        else ("0", "0")
    return {"surfaces": surfaces, "people": int(people),
            "records": int(records)}


def record(email, surface, status="subscribed", source="manual"):
    person = normalize_person(email)
    if not EMAIL_RE.match(person):
        raise ValueError("not an email-shaped person key: %r" % email)
    if status not in STATUSES:
        raise ValueError("status must be one of %s" % (STATUSES,))
    known = run("select 1 from successbrian_os.audience_channels "
                "where slug = :'p0'", (surface,))
    if not known:
        raise ValueError("unknown surface %r (not in audience_channels)"
                         % surface)
    rows = run(
        "insert into successbrian_os.subscription_registry"
        " (person_key, surface, status, source)"
        " values (:'p0', :'p1', :'p2', :'p3')"
        " on conflict (person_key, surface) do update set"
        " status = excluded.status, source = excluded.source,"
        " last_seen_at = now()"
        " returning id || '|' || person_key || '|' || surface"
        " || '|' || status",
        (person, surface, status, source))
    return rows[0] if rows else ""


def check(email):
    person = normalize_person(email)
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'surface', surface, 'status', status, 'source', source,"
        "'last_seen_at', last_seen_at) order by surface), '[]') "
        "from successbrian_os.subscription_registry "
        "where person_key = :'p0'", (person,))
    return {"person_key": person,
            "rows": json.loads(rows[0]) if rows else []}


def selftest():
    assert normalize_person("  Foo@Example.COM ") == "foo@example.com"
    assert EMAIL_RE.match("a@b.co")
    assert not EMAIL_RE.match("not-an-email")
    c = census()
    slugs = [s["surface"] for s in c["surfaces"]]
    assert "substack" in slugs, slugs
    assert "systeme-io" in slugs, slugs
    probe = "selftest-probe@example.invalid"
    try:
        out = record(probe, "substack", "subscribed", "selftest")
        assert probe in out and "subscribed" in out, out
        # Upsert, not duplicate: second record flips status, one row.
        record(probe, "substack", "unsubscribed", "selftest")
        got = check(probe)
        assert len(got["rows"]) == 1, got
        assert got["rows"][0]["status"] == "unsubscribed", got
        try:
            record(probe, "no-such-surface", "subscribed", "selftest")
            raise AssertionError("unknown surface accepted")
        except ValueError:
            pass
    finally:
        run("delete from successbrian_os.subscription_registry "
            "where person_key = :'p0' and source = 'selftest'", (probe,))
    assert check(probe)["rows"] == []
    print("SUBSCRIPTION_REGISTRY_OK surfaces=%d people=%d records=%d"
          % (len(slugs), c["people"], c["records"]))


def main(argv):
    args = argv[1:]
    try:
        if "--selftest" in args:
            selftest()
        elif "--record" in args:
            email = args[args.index("--record") + 1]

            def opt(name, default=None):
                return args[args.index(name) + 1] if name in args \
                    else default
            print(record(email, opt("--surface"),
                         opt("--status", "subscribed"),
                         opt("--source", "manual")))
        elif "--check" in args:
            print(json.dumps(check(args[args.index("--check") + 1]),
                             indent=1))
        else:
            c = census()
            if "--json" in args:
                print(json.dumps(c, indent=1))
            else:
                for s in c["surfaces"]:
                    print("%-18s %-12s subscribed=%d unsubscribed=%d "
                          "unknown=%d people=%d"
                          % (s["surface"], s["kind"], s["subscribed"],
                             s["unsubscribed"], s["unknown"], s["people"]))
                print("TOTAL people=%d records=%d"
                      % (c["people"], c["records"]))
    except (ValueError, RuntimeError, IndexError) as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
