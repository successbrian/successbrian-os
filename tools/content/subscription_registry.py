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
- --import-csv FILE --surface SLUG [--dry-run] [--source SRC]:
  import one surface's exported subscriber/contact CSV (the export
  route every surface offers; no surface API is assumed). Email
  column auto-detected (email / e-mail / email address / subscriber
  email / contact email) or named with --email-column; optional
  status column auto-detected and mapped (active/confirmed ->
  subscribed, inactive/unsubscribed -> unsubscribed, anything else
  -> unknown); no status column means the export is a subscriber
  list, so rows land subscribed. Duplicate emails in one file:
  last row wins. Invalid emails are counted and skipped, never
  stored. --dry-run parses and counts without writing.
- --selftest: normalization probes + live invariants; writes one
  probe row (source=selftest) and deletes it again.

Usage: subscription_registry.py [--census] [--json]
       subscription_registry.py --record EMAIL --surface SLUG
           [--status STATUS] [--source SRC]
       subscription_registry.py --check EMAIL
       subscription_registry.py --import-csv FILE --surface SLUG
           [--dry-run] [--source SRC] [--email-column NAME]
       subscription_registry.py --selftest
"""
import csv
import json
import os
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


EMAIL_COLUMNS = ("email", "e-mail", "email address", "subscriber email",
                 "contact email", "email_address")
STATUS_COLUMNS = ("status", "subscription status", "subscribed",
                  "state")
STATUS_MAP = {
    "subscribed": "subscribed", "active": "subscribed",
    "confirmed": "subscribed", "yes": "subscribed",
    "true": "subscribed", "1": "subscribed",
    "unsubscribed": "unsubscribed", "inactive": "unsubscribed",
    "unsubscribe": "unsubscribed", "no": "unsubscribed",
    "false": "unsubscribed", "0": "unsubscribed",
}


def parse_import_csv(path, email_column=None):
    """Parse an export CSV -> ({person: status}, invalid_count).

    Last row wins on duplicate emails. Raises ValueError when no
    email column can be found - a wrong-file import must fail loud,
    never import zero rows silently.
    """
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("csv has no header row: %s" % path)
        fields = { (fn or "").strip().lower(): fn
                   for fn in reader.fieldnames }
        email_field = None
        if email_column:
            email_field = fields.get(email_column.strip().lower())
            if not email_field:
                raise ValueError("email column %r not in %s"
                                 % (email_column, reader.fieldnames))
        else:
            for cand in EMAIL_COLUMNS:
                if cand in fields:
                    email_field = fields[cand]
                    break
        if not email_field:
            raise ValueError("no email column found in %s (headers: %s)"
                             % (path, reader.fieldnames))
        status_field = None
        for cand in STATUS_COLUMNS:
            if cand in fields:
                status_field = fields[cand]
                break
        people = {}
        invalid = 0
        for row in reader:
            person = normalize_person(row.get(email_field) or "")
            if not person:
                continue
            if not EMAIL_RE.match(person):
                invalid += 1
                continue
            if status_field:
                raw = (row.get(status_field) or "").strip().lower()
                status = STATUS_MAP.get(raw, "unknown")
            else:
                status = "subscribed"
            people[person] = status
    return people, invalid


def import_csv(path, surface, source=None, dry_run=False,
               email_column=None):
    known = run("select 1 from successbrian_os.audience_channels "
                "where slug = :'p0'", (surface,))
    if not known:
        raise ValueError("unknown surface %r (not in audience_channels)"
                         % surface)
    people, invalid = parse_import_csv(path, email_column)
    counts = {st: sum(1 for v in people.values() if v == st)
              for st in STATUSES}
    result = {"surface": surface, "file": os.path.basename(path),
              "people": len(people), "invalid_skipped": invalid,
              "counts": counts, "dry_run": dry_run,
              "written": 0}
    if dry_run or not people:
        return result
    src = source or ("csv-import:" + os.path.basename(path))
    # One statement, values escaped as SQL literals (single quotes
    # doubled; emails already passed EMAIL_RE, surface/source are
    # operator-supplied and escaped the same way).
    def lit(v):
        return "'" + v.replace("'", "''") + "'"
    values = ", ".join("(%s, %s, %s, %s)"
                       % (lit(person), lit(surface), lit(status),
                          lit(src))
                       for person, status in sorted(people.items()))
    rows = run(
        "insert into successbrian_os.subscription_registry"
        " (person_key, surface, status, source) values " + values +
        " on conflict (person_key, surface) do update set"
        " status = excluded.status, source = excluded.source,"
        " last_seen_at = now() returning id")
    # psql appends an "INSERT 0 n" command tag line after RETURNING.
    result["written"] = len([r for r in rows if r.isdigit()])
    result["source"] = src
    return result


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
    # CSV import probes: dedupe last-wins, invalid skipped, status map.
    import tempfile
    fd, tmp = tempfile.mkstemp(suffix=".csv")
    try:
        with os.fdopen(fd, "w", newline="") as f:
            f.write("Email Address,Status\n")
            f.write("Probe-One@Example.invalid,active\n")
            f.write("probe-two@example.invalid,unsubscribed\n")
            f.write("probe-one@example.invalid,inactive\n")
            f.write("not-an-email,active\n")
            f.write("probe-three@example.invalid,mystery\n")
        dry = import_csv(tmp, "systeme-io", dry_run=True)
        assert dry["people"] == 3 and dry["invalid_skipped"] == 1, dry
        assert dry["counts"] == {"subscribed": 0, "unsubscribed": 2,
                                 "unknown": 1}, dry
        assert dry["written"] == 0, dry
        live = import_csv(tmp, "systeme-io", source="selftest-import")
        assert live["written"] == 3, live
        got = check("probe-one@example.invalid")
        assert got["rows"][0]["status"] == "unsubscribed", got
        try:
            import_csv(tmp, "no-such-surface")
            raise AssertionError("unknown surface accepted on import")
        except ValueError:
            pass
    finally:
        run("delete from successbrian_os.subscription_registry "
            "where source = 'selftest-import'")
        os.unlink(tmp)
    assert check("probe-one@example.invalid")["rows"] == []
    print("SUBSCRIPTION_REGISTRY_OK import=1 surfaces=%d people=%d records=%d"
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
        elif "--import-csv" in args:
            def opt(name, default=None):
                return args[args.index(name) + 1] if name in args \
                    else default
            print(json.dumps(import_csv(
                args[args.index("--import-csv") + 1],
                opt("--surface"), opt("--source"),
                dry_run="--dry-run" in args,
                email_column=opt("--email-column")), indent=1))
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
