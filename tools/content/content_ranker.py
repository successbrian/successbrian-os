#!/usr/bin/env python3
"""content_ranker.py - B56 piece 6 (content-system s3 prioritization, v1).

Spec CONTENT_SYSTEM_SPEC.md section 3: the ranker scores ideas for
slot-filling. Ranking basis is DEFAULT (visits -> contacts -> revenue)
until Brian rules money-first / goals-first / certainty-first; the
basis is a configuration value (--basis / CONTENT_RANKER_BASIS), never
a rebuild. Only the DEFAULT basis is implemented - naming another
basis refuses loudly rather than silently ranking on an unruled basis.

v1 is READ-ONLY and honest about its inputs. Live article_ideas has
no phrase tier / SERP volume / surface conversion columns, so those
spec inputs score as named unknowns (0, listed in `unknowns`), never
invented. What v1 scores from the real record:
  - readiness: angle present, promotion_path present, evidence present,
    serves_ref present (a positioned idea outranks a bare topic)
  - confidence word on the row (outstanding/high/solid/medium/low/thin;
    free-text confidence containing a known word counts at that word)
  - band present (audience band fit recorded)
  - ready-bank depth: a surface (serves_ref) with fewer live ideas
    gets a bank-floor boost - spec input (b)
  - freshness: newer ideas score higher, decaying over 60 days -
    spec input (d); campaign pull (c) has no dated-need table yet and
    is a named unknown.
Rejected ideas never rank. Every row carries its score breakdown so
a desk can see WHY, and ties break by id (deterministic).

Usage: content_ranker.py [--rank] [--limit N] [--json] [--basis NAME]
       content_ranker.py --selftest
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

DB = ["psql", "-d", "ecosystem_central", "-At"]
BASIS_DEFAULT = "visits-contacts-revenue"  # DEFAULT per spec s3
BANK_FLOOR = 10
CONFIDENCE = {"outstanding": 12, "high": 10, "solid": 7,
              "medium": 5, "low": 2, "thin": 1}


def run(sql):
    out = subprocess.run(DB + ["-c", sql], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [l for l in out.stdout.splitlines() if l.strip()]


def fetch_ideas():
    rows = run(
        "select coalesce(json_agg(json_build_object("
        "'id', id, 'raw_idea', coalesce(raw_idea,''), "
        "'serves_kind', coalesce(serves_kind,''), "
        "'serves_ref', coalesce(serves_ref,''), "
        "'band', coalesce(band,''), 'angle', coalesce(angle,''), "
        "'has_promotion', promotion_path is not null, "
        "'has_evidence', evidence is not null, "
        "'confidence', coalesce(confidence,''), 'stage', stage, "
        "'positioning_status', positioning_status, "
        "'age_days', extract(epoch from now()-created_at)/86400.0)), '[]') "
        "from campaignsdesk.article_ideas")
    return json.loads(rows[0]) if rows else []


def confidence_points(text):
    t = (text or "").strip().lower()
    if t in CONFIDENCE:
        return CONFIDENCE[t]
    for word, pts in sorted(CONFIDENCE.items(), key=lambda kv: -kv[1]):
        if word in t:
            return pts
    return 0


def score(idea, bank_depth):
    parts = {}
    parts["angle"] = 8 if idea["angle"].strip() else 0
    parts["promotion_path"] = 8 if idea["has_promotion"] else 0
    parts["evidence"] = 6 if idea["has_evidence"] else 0
    parts["serves_ref"] = 6 if idea["serves_ref"].strip() else 0
    parts["band"] = 4 if idea["band"].strip() else 0
    parts["confidence"] = confidence_points(idea["confidence"])
    depth = bank_depth.get(idea["serves_ref"].strip(), 0)
    parts["bank_floor"] = max(0, BANK_FLOOR - depth) if idea["serves_ref"].strip() else 0
    age = max(0.0, float(idea.get("age_days") or 0))
    parts["freshness"] = round(max(0.0, 10.0 * (1.0 - age / 60.0)), 2)
    unknowns = ["phrase_tier_serp", "surface_conversion", "campaign_pull"]
    return {"id": idea["id"], "score": round(sum(parts.values()), 2),
            "parts": parts, "unknowns": unknowns,
            "serves_ref": idea["serves_ref"], "stage": idea["stage"],
            "topic": idea["raw_idea"][:110]}


def rank(ideas=None, basis=BASIS_DEFAULT):
    if basis != BASIS_DEFAULT:
        raise ValueError(
            f"basis {basis!r} is not ruled/implemented; DEFAULT "
            f"{BASIS_DEFAULT!r} stands until Brian rules (spec s3)")
    ideas = fetch_ideas() if ideas is None else ideas
    live = [i for i in ideas if i["stage"] != "rejected"]
    bank = {}
    for i in live:
        ref = i["serves_ref"].strip()
        if ref:
            bank[ref] = bank.get(ref, 0) + 1
    ranked = sorted((score(i, bank) for i in live),
                    key=lambda r: (-r["score"], r["id"]))
    return {"basis": basis, "basis_is_default": True,
            "ideas_total": len(ideas), "ideas_ranked": len(ranked),
            "rejected_excluded": len(ideas) - len(live),
            "bank_depth": dict(sorted(bank.items())),
            "ranked": ranked}


def selftest():
    probe = [
        {"id": 1, "raw_idea": "ready", "serves_kind": "blog",
         "serves_ref": "thin-blog", "band": "both", "angle": "a",
         "has_promotion": True, "has_evidence": True,
         "confidence": "high", "stage": "idea",
         "positioning_status": "proposed", "age_days": 0},
        {"id": 2, "raw_idea": "bare", "serves_kind": "", "serves_ref": "",
         "band": "", "angle": "", "has_promotion": False,
         "has_evidence": False, "confidence": "", "stage": "idea",
         "positioning_status": "proposed", "age_days": 90},
        {"id": 3, "raw_idea": "dead", "serves_kind": "blog",
         "serves_ref": "thin-blog", "band": "", "angle": "a",
         "has_promotion": True, "has_evidence": True,
         "confidence": "outstanding", "stage": "rejected",
         "positioning_status": "proposed", "age_days": 0},
    ]
    r = rank(probe)
    assert [x["id"] for x in r["ranked"]] == [1, 2], r
    assert r["rejected_excluded"] == 1 and r["basis_is_default"]
    assert r["ranked"][0]["parts"]["bank_floor"] == BANK_FLOOR - 1
    assert r["ranked"][1]["parts"]["freshness"] == 0
    assert confidence_points("high - Brian designated") == 10
    try:
        rank(probe, basis="money-first")
        raise AssertionError("unruled basis must refuse")
    except ValueError:
        pass
    live = rank()
    assert live["ideas_ranked"] + live["rejected_excluded"] == live["ideas_total"]
    scores = [x["score"] for x in live["ranked"]]
    assert scores == sorted(scores, reverse=True)
    print(f"CONTENT_RANKER_OK live_ranked={live['ideas_ranked']} "
          f"rejected={live['rejected_excluded']} "
          f"top={live['ranked'][0]['id'] if live['ranked'] else '-'}")
    return 0


def main(argv):
    basis = os.environ.get("CONTENT_RANKER_BASIS", BASIS_DEFAULT)
    limit, as_json = 20, False
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--selftest":
            return selftest()
        elif a == "--rank":
            pass
        elif a == "--json":
            as_json = True
        elif a == "--limit":
            i += 1; limit = int(argv[i])
        elif a == "--basis":
            i += 1; basis = argv[i]
        else:
            print(f"unknown arg {a}", file=sys.stderr); return 2
        i += 1
    try:
        result = rank(basis=basis)
    except ValueError as e:
        print(f"REFUSED: {e}", file=sys.stderr); return 3
    result["ranked"] = result["ranked"][:limit]
    if as_json:
        print(json.dumps(result, indent=1))
    else:
        print(f"basis={result['basis']} (DEFAULT) ranked="
              f"{result['ideas_ranked']} rejected_excluded="
              f"{result['rejected_excluded']}")
        for r in result["ranked"]:
            print(f"{r['score']:6.2f} id={r['id']} [{r['serves_ref'] or '-'}] "
                  f"{r['topic']}")
        print("CONTENT_RANKER_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
