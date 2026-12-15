#!/usr/bin/env python3
"""daily_intel_lens_dryrun.py — proof piece for Brian's daily intel analysis
design (2026-12-14 23:53 CST). Code-only lens bucketing over the last 24h of
second_brain + captures: no model call, nothing filed as a decision.
Proves intake volume/shape; real lenses wait on combing fact rows (gate G2).
"""
import json, subprocess, sys
LENSES = {
 "blog_idea": ["blog","article idea","substack","seo","reader"],
 "fix_article": ["article","published","correction","outdated","fix older"],
 "money_idea": ["money","income","revenue","commission","price","$","sell","offer"],
 "enhancement": ["enhancement","improve","wiring","checker","automation","fix","gap"],
 "contradiction": ["contradiction","conflict","violates","ruling","supersed"],
 "useful": ["intel","fact","entity","summary","anythingllm","postgresql"],
}
def rows(sql):
    out = subprocess.run(["psql","-d","ecosystem_central","-At","-F","\t","-c",sql],
                         capture_output=True, text=True)
    if out.returncode: print(out.stderr, file=sys.stderr); sys.exit(2)
    return [l.split("\t") for l in out.stdout.strip().splitlines() if l]
def main():
    sb = rows("select id, coalesce(topic,'') from altair.second_brain where created_at>now()-interval '24 hours'")
    cap = rows("select id, coalesce(title,'') from atlas.scattered_captures where created_at>now()-interval '24 hours'")
    items = [("sb",i,t) for i,t in sb] + [("cap",i,t) for i,t in cap]
    buckets = {k: [] for k in LENSES}; unbucketed = 0
    for src,i,t in items:
        low = t.lower(); hit = False
        for lens, words in LENSES.items():
            if any(w in low for w in words):
                buckets[lens].append(f"{src}:{i} {t[:90]}"); hit = True
        if not hit: unbucketed += 1
    result = {"window_hours":24,"second_brain_new":len(sb),"captures_new":len(cap),
              "lens_counts":{k:len(v) for k,v in buckets.items()},
              "unbucketed":unbucketed,
              "samples":{k:v[:3] for k,v in buckets.items()}}
    print(json.dumps(result, indent=1))
    print("DAILY_INTEL_DRYRUN_OK")
if __name__ == "__main__":
    main()
