#!/usr/bin/env python3
"""content_dedupe.py - B56 piece 2 (content-system s2 data model, part 1).

Spec CONTENT_SYSTEM_SPEC.md section 2: deduplication is a rule, not a
hope - one record per topic per surface, enforced by the s2 machinery
check on normalized topic + serves_ref; and every idea carries a
source tag (which process/person filed it). In the live schema the
source tag is campaignsdesk.article_ideas.origin (already populated);
this tool is the check that keeps both rules true:

- --audit: read-only report over article_ideas: source-tag coverage
  (origin missing/blank), serves_ref gaps, and duplicate groups on
  normalized raw_idea + serves_ref (rejected rows excluded - a
  rejected topic may be re-filed). Prints CONTENT_DEDUPE_OK when the
  audit itself ran; gaps are reported as counts, never hidden and
  never auto-fixed (merging duplicates is a desk decision).
- --gaps: list the live ideas behind the audit counts (missing
  serves_ref and/or origin) with id/stage/origin/topic head, so a
  desk pass can place them; placement is a judgment, never auto-done
  here (B56 piece 3, cycle 2130).
- --check TOPIC --serves REF: pre-filing guard. Exit 0 + CLEAR when
  no live idea matches the normalized topic on that surface; exit 3
  + DUPLICATE with the matching id(s) when one does, so a filer
  merges into the existing record instead of creating a second one.
- --selftest: normalization probes (pure) + live audit invariants.

Normalization: lowercase, every run of non-alphanumerics -> one
space, trimmed. Same rule in Python and in the audit SQL grouping
(done in Python over fetched rows, so there is one implementation).

Usage: content_dedupe.py [--audit] [--json] [--gaps]
       content_dedupe.py --check "topic" --serves REF
       content_dedupe.py --selftest
"""
import json
import re
import subprocess
import sys

DB = ["psql", "-d", "ecosystem_central", "-At"]


def normalize(topic):
    return re.sub(r"[^a-z0-9]+", " ", (topic or "").lower()).strip()


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch_ideas():
    # JSON, not delimiter-split: raw_idea free text carries tabs and
    # newlines that break any column-separator parsing.
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'id', id, 'raw_idea', coalesce(raw_idea,''), "
        "'serves_ref', coalesce(serves_ref,''), "
        "'origin', coalesce(origin,''), 'stage', stage)), '[]') "
        "from campaignsdesk.article_ideas")
    return json.loads(rows[0]) if rows else []


def audit(ideas=None):
    ideas = fetch_ideas() if ideas is None else ideas
    live = [i for i in ideas if i["stage"] != "rejected"]
    groups = {}
    for i in live:
        key = (normalize(i["raw_idea"]), i["serves_ref"].strip())
        if key[0]:
            groups.setdefault(key, []).append(i["id"])
    dupes = [{"topic": k[0], "serves_ref": k[1], "ids": sorted(v)}
             for k, v in sorted(groups.items()) if len(v) > 1]
    origins = {}
    for i in ideas:
        origins[i["origin"].strip() or "(missing)"] = \
            origins.get(i["origin"].strip() or "(missing)", 0) + 1
    return {
        "ideas_total": len(ideas),
        "ideas_live": len(live),
        "source_tag_missing": sum(1 for i in ideas
                                  if not i["origin"].strip()),
        "serves_ref_missing": sum(1 for i in ideas
                                  if not i["serves_ref"].strip()),
        "duplicate_groups": dupes,
        "origins": dict(sorted(origins.items(),
                               key=lambda kv: -kv[1])),
    }


def check(topic, serves, ideas=None):
    ideas = fetch_ideas() if ideas is None else ideas
    want = normalize(topic)
    hits = [i["id"] for i in ideas
            if i["stage"] != "rejected"
            and normalize(i["raw_idea"]) == want
            and i["serves_ref"].strip() == (serves or "").strip()]
    return sorted(hits)


def gaps(ideas=None):
    """Live ideas missing serves_ref and/or origin, oldest first."""
    ideas = fetch_ideas() if ideas is None else ideas
    out = []
    for i in sorted(ideas, key=lambda x: x["id"]):
        if i["stage"] == "rejected":
            continue
        missing = [f for f in ("serves_ref", "origin")
                   if not i[f].strip()]
        if missing:
            out.append({"id": i["id"], "stage": i["stage"],
                        "origin": i["origin"].strip() or "(missing)",
                        "missing": missing,
                        "topic": " ".join(i["raw_idea"].split())[:100]})
    return out


def selftest():
    probes = [
        ("Hello,  World!", "hello world"),
        ("  AI--Builders: Q&A  ", "ai builders q a"),
        ("", ""),
        (None, ""),
        ("Same Topic", normalize("same   topic")),
    ]
    for raw, want in probes:
        assert normalize(raw) == want, (raw, normalize(raw), want)
    fixture = [
        {"id": 1, "raw_idea": "Same Topic!", "serves_ref": "blog-a",
         "origin": "brian", "stage": "idea"},
        {"id": 2, "raw_idea": "same topic", "serves_ref": "blog-a",
         "origin": "", "stage": "candidate"},
        {"id": 3, "raw_idea": "same topic", "serves_ref": "blog-b",
         "origin": "system", "stage": "idea"},
        {"id": 4, "raw_idea": "same topic", "serves_ref": "blog-a",
         "origin": "system", "stage": "rejected"},
        {"id": 5, "raw_idea": "other", "serves_ref": "",
         "origin": "brian", "stage": "idea"},
    ]
    a = audit(fixture)
    assert a["ideas_total"] == 5 and a["ideas_live"] == 4, a
    assert a["source_tag_missing"] == 1, a
    assert a["serves_ref_missing"] == 1, a
    assert len(a["duplicate_groups"]) == 1, a
    assert a["duplicate_groups"][0]["ids"] == [1, 2], a
    assert check("SAME topic", "blog-a", fixture) == [1, 2]
    assert check("same topic", "blog-b", fixture) == [3]
    assert check("brand new", "blog-a", fixture) == []
    g = gaps(fixture)
    assert [x["id"] for x in g] == [2, 5], g
    assert g[0]["missing"] == ["origin"], g
    assert g[1]["missing"] == ["serves_ref"], g
    live = audit()
    assert live["ideas_total"] >= live["ideas_live"] > 0, live
    assert sum(live["origins"].values()) == live["ideas_total"], live
    print("CONTENT_DEDUPE_OK selftest probes=5 fixture=ok "
          f"live_total={live['ideas_total']} "
          f"live_dupes={len(live['duplicate_groups'])} "
          f"source_missing={live['source_tag_missing']} "
          f"serves_missing={live['serves_ref_missing']}")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--gaps" in argv:
        g = gaps()
        for x in g:
            print(f"GAP id={x['id']} stage={x['stage']} "
                  f"origin={x['origin']} "
                  f"missing={','.join(x['missing'])} "
                  f"topic={x['topic']!r}")
        print(f"CONTENT_DEDUPE_GAPS_OK gaps={len(g)}")
        return 0
    if "--check" in argv:
        topic = argv[argv.index("--check") + 1]
        serves = (argv[argv.index("--serves") + 1]
                  if "--serves" in argv else "")
        hits = check(topic, serves)
        if hits:
            print(f"DUPLICATE ids={','.join(map(str, hits))} "
                  f"serves={serves} topic={normalize(topic)!r} - "
                  "merge into the existing record, do not re-file")
            return 3
        print(f"CLEAR serves={serves} topic={normalize(topic)!r}")
        return 0
    a = audit()
    if "--json" in argv:
        print(json.dumps(a, indent=1))
    else:
        print(f"article_ideas total={a['ideas_total']} "
              f"live={a['ideas_live']} "
              f"source_tag_missing={a['source_tag_missing']} "
              f"serves_ref_missing={a['serves_ref_missing']} "
              f"duplicate_groups={len(a['duplicate_groups'])}")
        print("origins:", a["origins"])
        for d in a["duplicate_groups"]:
            print("DUPE", d)
    print("CONTENT_DEDUPE_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
