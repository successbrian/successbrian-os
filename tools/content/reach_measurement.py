#!/usr/bin/env python3
"""reach_measurement.py - B56 piece 18 (content-system s6 reach door).

Spec CONTENT_SYSTEM_SPEC.md section 6 + piece 10/14 gaps:
successbrian_os.reach_daily_activity carries the daily reach rows
(blog/contacts/email/links measured by their own fills), but
medium/substack have NO rows at all and contacts/captured sits
unmeasured, and no door existed to record a desk-measured value
except hand SQL. This piece is that door, desk-driven:

  --report (default)  latest row per platform/metric, expected
                      platforms named, absent/unmeasured legs
                      named as gaps (never reported as zero)
  --record --platform P --metric M --value N --source TEXT
           [--day YYYY-MM-DD] [--notes TEXT] [--go]
                      dry-run by default; --go writes exactly one
                      measured row and reads it back. An existing
                      UNMEASURED placeholder for the same
                      (day, platform, metric) is filled in; an
                      existing MEASURED row is never overwritten.
                      Refuses: platform outside the spec s6 set,
                      metric not snake_case, value unparseable or
                      negative, future/invalid day, empty source.
  --check             machinery guard: report queryable, gaps named
                      (absent medium/substack rows are a desk gap,
                      not a machinery failure - piece 10/14 rule)
  --selftest          pure record-decision fixtures, no I/O

Honesty rules: the tool never invents a value and never bulk-
records - a reach number is desk-supplied fact with its source
named, one row at a time. Blog/links rows keep their own fills;
this door refuses to overwrite any measured row, theirs included.
"""
import json
import re
import subprocess
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

DB = ["psql", "-d", "ecosystem_central", "-At", "-v", "ON_ERROR_STOP=1"]
PLATFORMS = ["blog", "contacts", "email", "links", "medium", "substack"]
METRIC_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def esc(s):
    return str(s).replace("'", "''")


def fetch():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'platform', platform, 'metric', metric, 'day', day_date, "
        "'value', value, 'is_measured', is_measured, "
        "'source', source)), '[]') "
        "from (select distinct on (platform, metric) * "
        "from successbrian_os.reach_daily_activity "
        "order by platform, metric, day_date desc) r")
    total = run("select count(*) from successbrian_os.reach_daily_activity")
    return {"latest": json.loads(rows[0]) if rows else [],
            "total_rows": int(total[0]) if total else 0}


def summarize(data):
    gaps = []
    seen = {r["platform"] for r in data["latest"]}
    for p in PLATFORMS:
        if p not in seen:
            gaps.append(f"reach platform '{p}' has no rows - desk "
                        f"records via --record, never assumed zero")
    for r in sorted(data["latest"],
                    key=lambda x: (x["platform"], x["metric"])):
        if not r["is_measured"]:
            gaps.append(f"{r['platform']}/{r['metric']} latest "
                        f"{r['day']} unmeasured (value null, "
                        f"is_measured=false) - not zero")
    return {**data, "gaps": gaps}


def record_decision(platform, metric, value, day, source, existing,
                    today=None):
    """Pure: returns (action, reason). existing: None, or dict with
    is_measured for the same (day, platform, metric)."""
    today = today or date.today()
    if platform not in PLATFORMS:
        return ("refuse", f"platform {platform!r} not in spec s6 set "
                          f"{PLATFORMS}")
    if not METRIC_RE.match(metric or ""):
        return ("refuse", f"metric {metric!r} not snake_case")
    try:
        val = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return ("refuse", f"value {value!r} unparseable")
    if val < 0:
        return ("refuse", f"value {value!r} negative")
    try:
        d = date.fromisoformat(day)
    except (TypeError, ValueError):
        return ("refuse", f"day {day!r} not YYYY-MM-DD")
    if d > today:
        return ("refuse", f"day {day} is in the future")
    if not (source or "").strip():
        return ("refuse", "source is required - a measured value "
                          "names where it was measured")
    if existing and existing.get("is_measured"):
        return ("refuse", "measured row already exists for "
                          "(day, platform, metric); never overwritten")
    if existing:
        return ("fill_placeholder",
                "unmeasured placeholder exists; fill it in")
    return ("insert", "no row for (day, platform, metric)")


def existing_row(day, platform, metric):
    rows = run(
        "select json_build_object('id', id, 'value', value, "
        "'is_measured', is_measured, 'source', source) "
        "from successbrian_os.reach_daily_activity "
        f"where day_date='{esc(day)}' and platform='{esc(platform)}' "
        f"and metric='{esc(metric)}'")
    return json.loads(rows[0]) if rows else None


def do_record(args):
    opts = {}
    i = 0
    while i < len(args):
        if args[i] == "--go":
            opts["go"] = True
            i += 1
        elif args[i].startswith("--") and i + 1 < len(args):
            opts[args[i][2:]] = args[i + 1]
            i += 2
        else:
            i += 1
    platform = opts.get("platform", "")
    metric = opts.get("metric", "")
    value = opts.get("value", "")
    day = opts.get("day", date.today().isoformat())
    source = opts.get("source", "")
    notes = opts.get("notes", "")
    existing = None
    if platform in PLATFORMS and METRIC_RE.match(metric or ""):
        try:
            date.fromisoformat(day)
            existing = existing_row(day, platform, metric)
        except ValueError:
            existing = None
    action, reason = record_decision(platform, metric, value, day,
                                     source, existing)
    print(f"record {day} {platform}/{metric}={value} "
          f"source={source!r}: {action} ({reason})")
    if action == "refuse":
        return 1
    if not opts.get("go"):
        print("dry-run: nothing written (add --go to write one row)")
        return 0
    if action == "fill_placeholder":
        run("update successbrian_os.reach_daily_activity set "
            f"value={Decimal(str(value))}, is_measured=true, "
            f"source='{esc(source)}', notes='{esc(notes)}', "
            "captured_at=now() "
            f"where day_date='{esc(day)}' "
            f"and platform='{esc(platform)}' "
            f"and metric='{esc(metric)}' and is_measured=false")
    else:
        run("insert into successbrian_os.reach_daily_activity "
            "(day_date, platform, metric, value, is_measured, "
            "source, notes) values "
            f"('{esc(day)}', '{esc(platform)}', '{esc(metric)}', "
            f"{Decimal(str(value))}, true, '{esc(source)}', "
            f"'{esc(notes)}')")
    back = existing_row(day, platform, metric)
    print(f"read-back: {json.dumps(back)}")
    if not back or not back["is_measured"]:
        print("ERROR: read-back not measured")
        return 1
    return 0


def report():
    s = summarize(fetch())
    print(f"REACH_MEASUREMENT total_rows={s['total_rows']} "
          f"platform_metrics={len(s['latest'])}")
    for r in sorted(s["latest"],
                    key=lambda x: (x["platform"], x["metric"])):
        print(f"  {r['platform']}/{r['metric']} {r['day']} "
              f"value={r['value']} measured={r['is_measured']} "
              f"source={r['source']!r}")
    for g in s["gaps"]:
        print(f"GAP {g}")
    return s


def selftest():
    today = date(2026, 12, 12)
    cases = [
        (("medium", "views", "10", "2026-12-11", "Medium stats",
          None), "insert"),
        (("contacts", "captured", "3", "2026-12-11", "CRM export",
          {"is_measured": False}), "fill_placeholder"),
        (("blog", "post_views_total", "91", "2026-12-11", "guess",
          {"is_measured": True}), "refuse"),
        (("myspace", "views", "1", "2026-12-11", "x", None),
         "refuse"),
        (("medium", "Views!", "1", "2026-12-11", "x", None),
         "refuse"),
        (("medium", "views", "-1", "2026-12-11", "x", None),
         "refuse"),
        (("medium", "views", "abc", "2026-12-11", "x", None),
         "refuse"),
        (("medium", "views", "1", "2026-12-13", "x", None),
         "refuse"),
        (("medium", "views", "1", "2026-12-11", "", None), "refuse"),
        (("substack", "subscribers", "0", "2026-12-12",
          "Substack dashboard", None), "insert"),
    ]
    for args, want in cases:
        got, _ = record_decision(*args, today=today)
        assert got == want, (args, want, got)
    s = summarize({"latest": [
        {"platform": "blog", "metric": "post_views_total",
         "day": "2026-12-11", "value": 90, "is_measured": True,
         "source": "fill"},
        {"platform": "contacts", "metric": "captured",
         "day": "2026-12-11", "value": None, "is_measured": False,
         "source": ""}], "total_rows": 2})
    assert any("medium" in g for g in s["gaps"])
    assert any("contacts/captured" in g for g in s["gaps"])
    print(f"REACH_MEASUREMENT_SELFTEST_OK fixtures={len(cases) + 2}")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--record" in argv:
        return do_record(argv[argv.index("--record") + 1:])
    if "--check" in argv:
        report()
        print("REACH_MEASUREMENT_OK")
        return 0
    report()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
