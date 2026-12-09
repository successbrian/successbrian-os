#!/usr/bin/env python3
"""
Intel evaluator for Altair: score an intel item against the ecosystem's
goals, deterministically, with the evidence attached.

PURPOSE:
    Given an intel item (an Intel Bridge capture by id, or raw text),
    answer the questions Altair must answer about any intel, in code:
      1. Which live goals does this serve? (ranked, with the matched
         terms as evidence — never a bare claim)
      2. What kind of intel is it? (plain type label first, per Brian's
         2026-12-08 idea-label-first rule)
      3. Does it carry measurements and a source, or is it bare claims?
      4. If it touches blog writing / models / quants, does it pass the
         quality-and-speed standard (altair.second_brain id 109937)?
      5. Are the matched goals' briefs fresh, Brian-worded, and moving?

WHY:
    Brian (2026-12-09): "actual python code, so Altair can evaluate
    Intel" — and the standing SBOS pattern for Altair-tier minds: flow
    control and judgment scaffolding live in Python so the chat model
    paraphrases a computed verdict instead of inventing one (the same
    reason planning.py and briefing.py are scaffolds). Altair's goal
    doctrine ("GOALS ARE THE POINT", his AGENTS.md, Brian 2026-10-29)
    existed as prose; the goal briefs (successbrian_os.goal_briefs)
    fed Einstein's planner but nothing Altair runs. This tool is the
    missing consumer: it reads the briefs + goal harness state and
    turns them into an evaluation Altair can speak from.

    Doctrine encoded here:
    - Which-goal-does-this-serve is a test, not a vibe: an item that
      serves no live goal is flagged ORPHAN — machinery/intel serving
      no live goal is a defect to surface (Brian, 2026-10-29).
    - Evidence class is always labeled: MEASURED / ESTIMATED /
      ESTIMATOR / BARE-CLAIM, per the blog-writing standard (second
      brain 109937) and Brian's verification-over-velocity rule.
    - Quant floor for writing: Q4 absolute floor, Q6 standard; Q3/Q2/
      IQ3-class flagged BELOW-FLOOR (Brian, 2026-10-25).
    - Unknown stays unknown: no match is reported as NO MATCH, never
      smoothed into a negative claim about the intel itself.

CALLED BY:
    - Altair's chat loop / routines when an intel item needs judging
      (capture triage, Brian asking "what is this and what is it for").
    - Humans: python3 intel_eval.py --capture-id 5031 [--save] [--json]
              python3 intel_eval.py --text "..." [--title "..."]
              python3 intel_eval.py --selftest

NOTES:
    --save records the verdict in successbrian_os.intel_evaluations
    (created idempotently at startup, the goal_harness pattern).
    The tool never routes, promotes, discards, sends, or buys: it
    evaluates. Acting on the verdict is a separate, gated step.
"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone

import os as _os
_sys_path_dir = _os.path.dirname(_os.path.abspath(__file__))
# sbos_common lives in tools/ (one level up from tools/altair/)
_sys_candidates = [_os.path.dirname(_sys_path_dir), _sys_path_dir]
for _p in _sys_candidates:
    if _p not in sys.path:
        sys.path.insert(0, _p)
import sbos_common  # noqa: E402

STOPWORDS = set("""
a an the and or of to in on for with by at from as is are was were be been
it its this that these those i you he she we they my his her our their me
him us them what which who whom when where why how all any both each few
more most other some such no nor not only own same so than too very can
will just should now into over under again further then once here there
about would there their been have has had having do does did doing but if
or because until while per via etc one two also get got make made using
use used way ways new first last long great little own right old year
years time people way day man world life hand part child eye woman place
work week case point government company system each learn""".split())

# Plain type labels (idea-label-first, Brian 2026-12-08). First matching
# class with >=2 signal hits wins; signals are evidence, listed in output.
TYPE_SIGNALS = {
    "price/market intel": ["$", "price", "sold", "listing", "in stock",
                           "sold out", "shipping", "discount", "% off"],
    "hardware/build": ["gpu", "v100", "pcie", "ram", "ddr", "xeon", "psu",
                       "motherboard", "backplane", "vram", "server",
                       "rack", "board", "slot", "watt"],
    "blog/content": ["blog", "article", "seo", "substack", "post",
                     "audience", "traffic", "keyword", "content"],
    "money opportunity": ["commission", "affiliate", "sponsor", "income",
                          "revenue", "$/mo", "per sale", "payout"],
    "people/contact": ["contact", "lead", "downline", "sponsor upline",
                       "facebook friend", "phone", "email address"],
    "system/tooling": ["script", "python", "cron", "table", "database",
                       "pipeline", "automation", "tool", "code"],
    "model/inference": ["quant", "q4", "q6", "q8", "tok/s", "tokens/s",
                        "llama", "gguf", "inference", "context",
                        "perplexity", "kl divergence", "tensor split",
                        "layer split"],
}

WRITING_SIGNALS = ["shakespeare", "blog", "article", "writing", "quant",
                   "llama 3.3", "70b"]
BELOW_FLOOR_QUANTS = ["iq3", "q3_k", "q2_k", "q2 ", "iq2", "q3 "]
MEASUREMENT_RE = re.compile(
    r"\d[\d,\.]*\s*(\$|%|gb|gib|tb|mb|w\b|tok/s|tokens/s|t/s|gb/s|mhz|ghz|"
    r"cores?|x16|x8|days?|hours?|months?)", re.I)
URL_RE = re.compile(r"https?://\S+")
MEASURED_WORDS = ["measured", "benchmark", "bench", "verified", "tested"]
ESTIMATE_WORDS = ["estimate", "estimated", "extrapolat", "roughly",
                  "about ~", "approx"]


def tokens(text):
    return [t for t in re.findall(r"[a-z0-9][a-z0-9\.\-]*", text.lower())
            if len(t) > 2 and t not in STOPWORDS]


def _dict_rows(sql, params=None):
    """Query via sbos_common's connection factory, rows as dicts
    (pg_rows returns tuples; this tool wants named fields)."""
    import psycopg2.extras
    conn = sbos_common.connect()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def load_briefs():
    return _dict_rows(
        "SELECT goal_slug, brief_md, has_brian_words, origin_class, "
        "compiled_at, newest_source_at FROM successbrian_os.goal_briefs")


def load_harness():
    rows = _dict_rows(
        "SELECT goal_slug, tier, gated, due_early, last_movement_at "
        "FROM successbrian_os.goal_harness_state")
    return {r["goal_slug"]: r for r in rows}


def score_goals(intel_text, briefs):
    """IDF-weighted term overlap of the intel against every goal brief.

    Returns ranked list of dicts: slug, score, matched_terms (evidence),
    plus the brief's provenance/freshness facts. Deterministic.
    """
    intel_counts = Counter(tokens(intel_text))
    if not intel_counts:
        return []
    brief_tokens = {}
    doc_freq = Counter()
    for b in briefs:
        bt = Counter(tokens(b["brief_md"] + " " +
                            b["goal_slug"].replace("-", " ")))
        brief_tokens[b["goal_slug"]] = bt
        for term in bt:
            doc_freq[term] += 1
    n_docs = max(len(briefs), 1)
    results = []
    for b in briefs:
        bt = brief_tokens[b["goal_slug"]]
        matched = []
        score = 0.0
        for term, cnt in intel_counts.items():
            if term in bt:
                idf = math.log((n_docs + 1) / (doc_freq[term] + 1)) + 1.0
                w = idf * (1.0 + math.log(cnt))
                score += w
                matched.append((term, round(w, 2)))
        if score > 0:
            matched.sort(key=lambda x: -x[1])
            compiled = b["compiled_at"]
            stale = (b["newest_source_at"] is not None and
                     compiled is not None and
                     b["newest_source_at"] > compiled)
            results.append({
                "goal_slug": b["goal_slug"],
                "score": round(score, 2),
                "matched_terms": [t for t, _ in matched[:12]],
                "has_brian_words": b["has_brian_words"],
                "origin_class": b["origin_class"],
                "brief_stale": bool(stale),
            })
    results.sort(key=lambda r: -r["score"])
    return results


def classify_type(text):
    low = text.lower()
    hits = {}
    for label, signals in TYPE_SIGNALS.items():
        found = [s for s in signals if s in low]
        if len(found) >= 2:
            hits[label] = found
    if not hits:
        return "unclassified", []
    best = max(hits.items(), key=lambda kv: len(kv[1]))
    return best[0], best[1]


def evidence_class(text):
    low = text.lower()
    has_numbers = bool(MEASUREMENT_RE.search(text))
    has_url = bool(URL_RE.search(text))
    if any(w in low for w in MEASURED_WORDS) and has_numbers:
        cls = "MEASURED"
    elif any(w in low for w in ESTIMATE_WORDS):
        cls = "ESTIMATED"
    elif has_numbers:
        cls = "ESTIMATOR"  # numbers present, provenance unlabeled
    else:
        cls = "BARE-CLAIM"
    return {"class": cls, "has_measurements": has_numbers,
            "has_source_url": has_url}


def writing_standard_check(text):
    """Apply second_brain 109937 flags when intel touches writing/models."""
    low = text.lower()
    if not any(s in low for s in WRITING_SIGNALS):
        return None
    flags = []
    for q in BELOW_FLOOR_QUANTS:
        if q in low:
            flags.append(f"BELOW-FLOOR quant mentioned: {q.strip()} "
                         f"(Brian's floor: Q4 absolute, Q6 standard)")
    if "tok/s" in low or "tokens/s" in low or "t/s" in low:
        if not any(w in low for w in MEASURED_WORDS + ESTIMATE_WORDS):
            flags.append("Speed figure present with no measured/estimated "
                         "label (standard 109937 rule S-evidence)")
    if not flags:
        flags.append("No standard-109937 flags raised")
    return flags


def evaluate(title, text, capture_id=None, top=5):
    full = (title or "") + "\n" + (text or "")
    briefs = load_briefs()
    harness = load_harness()
    ranked = score_goals(full, briefs)
    top_matches = ranked[:top]
    for m in top_matches:
        h = harness.get(m["goal_slug"])
        if h:
            m["tier"] = h["tier"]
            m["gated"] = h["gated"]
            m["due_early"] = h["due_early"]
            lm = h["last_movement_at"]
            if lm is not None:
                days = (datetime.now(timezone.utc) -
                        lm.astimezone(timezone.utc)).days
                m["days_since_movement"] = days
    threshold = 6.0  # below this, overlap is vocabulary noise, not service
    serves = [m for m in top_matches if m["score"] >= threshold]
    label, label_evidence = classify_type(full)
    verdict = {
        "capture_id": capture_id,
        "title": title,
        "type_label": label,
        "type_evidence": label_evidence,
        "evidence": evidence_class(full),
        "serves_goals": serves,
        "orphan": len(serves) == 0,
        "writing_standard_flags": writing_standard_check(full),
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "evaluator": "tools/altair/intel_eval.py v1",
    }
    if verdict["orphan"]:
        verdict["note"] = ("Serves no live goal above threshold — per "
                           "Brian 2026-10-29, intel serving no live goal "
                           "is a defect to surface, not to file silently.")
    return verdict


def render_human(v):
    lines = []
    lines.append(f"INTEL EVALUATION — {v['title'] or '(untitled)'}")
    if v["capture_id"]:
        lines.append(f"Capture: #{v['capture_id']}")
    lines.append(f"Type: {v['type_label']} "
                 f"(evidence: {', '.join(v['type_evidence']) or 'none'})")
    ev = v["evidence"]
    lines.append(f"Evidence class: {ev['class']} | measurements: "
                 f"{'yes' if ev['has_measurements'] else 'no'} | "
                 f"source URL: {'yes' if ev['has_source_url'] else 'NO'}")
    if v["orphan"]:
        lines.append("Serves: NO LIVE GOAL above threshold (ORPHAN)")
        lines.append(f"Note: {v['note']}")
    else:
        lines.append("Serves:")
        for m in v["serves_goals"]:
            bits = [f"score {m['score']}",
                    f"terms: {', '.join(m['matched_terms'][:6])}",
                    f"origin {m['origin_class']}",
                    "Brian's words" if m["has_brian_words"]
                    else "no Brian words in brief"]
            if m.get("tier"):
                bits.append(f"tier {m['tier']}")
            if m.get("days_since_movement") is not None:
                bits.append(f"last movement {m['days_since_movement']}d ago")
            if m.get("brief_stale"):
                bits.append("BRIEF STALE")
            lines.append(f"  - {m['goal_slug']}: " + "; ".join(bits))
    if v["writing_standard_flags"]:
        lines.append("Blog-writing standard (SB 109937):")
        for f in v["writing_standard_flags"]:
            lines.append(f"  * {f}")
    return "\n".join(lines)


def ensure_schema():
    sbos_common.pg_exec(
        "CREATE TABLE IF NOT EXISTS successbrian_os.intel_evaluations ("
        "id serial PRIMARY KEY, capture_id int, title text, "
        "evaluated_at timestamptz NOT NULL DEFAULT now(), "
        "evaluator text, verdict jsonb NOT NULL)")


def save_verdict(v):
    ensure_schema()
    sbos_common.pg_exec(
        "INSERT INTO successbrian_os.intel_evaluations "
        "(capture_id, title, evaluator, verdict) VALUES "
        "(%s, %s, %s, %s)",
        params=(v["capture_id"], v["title"], v["evaluator"],
                json.dumps(v)))


def load_capture(capture_id):
    rows = _dict_rows(
        "SELECT id, title, raw_text, context FROM atlas.scattered_captures "
        "WHERE id = %s", params=(capture_id,))
    if not rows:
        raise SystemExit(f"capture {capture_id} not found")
    row = rows[0]
    text = (row["context"] or "") + "\n" + (row["raw_text"] or "")
    return row["title"], text


def selftest():
    sample_title = "V100 32GB price drop — Shakespeare Q8 blog seat"
    sample_text = (
        "Tesla V100 32GB PCIe sold at $938, in stock, shipping $40. "
        "Measured tensor split decode 28.6 tok/s for Llama 70B Q8_0 on "
        "4 cards; a Q4_K_M build was also listed. Source: "
        "https://example.com/listing — for the blog fleet's article "
        "writing, perplexity and quant quality matter.")
    v = evaluate(sample_title, sample_text)
    ok = True
    checks = []
    if v["type_label"] == "unclassified":
        checks.append("FAIL: type unclassified"); ok = False
    else:
        checks.append(f"PASS: type = {v['type_label']}")
    if v["evidence"]["has_source_url"] and v["evidence"]["has_measurements"]:
        checks.append("PASS: measurements + source detected")
    else:
        checks.append("FAIL: evidence detection"); ok = False
    if v["writing_standard_flags"]:
        checks.append("PASS: writing standard applied")
    else:
        checks.append("FAIL: writing standard not applied"); ok = False
    checks.append(f"goals ranked: "
                  f"{[m['goal_slug'] for m in v['serves_goals']]}")
    print("\n".join(checks))
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--capture-id", type=int)
    p.add_argument("--text")
    p.add_argument("--title")
    p.add_argument("--file")
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--json", action="store_true")
    p.add_argument("--save", action="store_true")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args()
    if args.selftest:
        return selftest()
    if args.capture_id:
        title, text = load_capture(args.capture_id)
    elif args.file:
        with open(args.file) as f:
            text = f.read()
        title = args.title
    elif args.text:
        title, text = args.title, args.text
    else:
        p.error("one of --capture-id / --text / --file / --selftest")
    v = evaluate(title, text, capture_id=args.capture_id, top=args.top)
    if args.save:
        save_verdict(v)
    if args.json:
        print(json.dumps(v, indent=2, default=str))
    else:
        print(render_human(v))
        if args.save:
            print("(saved to successbrian_os.intel_evaluations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
