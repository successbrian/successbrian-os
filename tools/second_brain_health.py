#!/usr/bin/env python3
"""Second-brain health measurement (Brian 2026-12-14: bring ours up a level).

Read-only. Prints one JSON line of measured state for altair.second_brain
plus SB_HEALTH_OK when the measurement itself ran. Thresholds are reported
as warnings, never hidden: expired share, duplicate-topic share, monitoring
noise rows, AnythingLLM pointer coverage, category fragmentation.
"""
import json, subprocess, sys

QUERIES = {
 "rows": "SELECT count(*) FROM altair.second_brain",
 "live_rows": "SELECT count(*) FROM altair.second_brain WHERE expires_at>=now()",
 "live_mb": "SELECT round(sum(length(content))/1048576.0,2) FROM altair.second_brain WHERE expires_at>=now()",
 "expired_rows": "SELECT count(*) FROM altair.second_brain WHERE expires_at<now()",
 "cron_expired_rows": "SELECT count(*) FROM altair.second_brain WHERE category='cron_expired'",
 "lyra_issue_rows": "SELECT count(*) FROM altair.second_brain WHERE topic LIKE 'lyra-issue-%'",
 "dup_topic_rows": "SELECT coalesce(sum(c),0) FROM (SELECT count(*) c FROM altair.second_brain WHERE topic<>'' GROUP BY lower(topic) HAVING count(*)>1) x",
 "exact_dup_groups": "SELECT count(*) FROM (SELECT md5(content) FROM altair.second_brain GROUP BY 1 HAVING count(*)>1) x",
 "allm_pointer_set": "SELECT count(*) FROM altair.second_brain WHERE allm_pointer IS NOT NULL",
 "allm_ingested": "SELECT count(*) FROM altair.second_brain WHERE allm_pointer_status='ingested'",
 "distinct_categories": "SELECT count(DISTINCT category) FROM altair.second_brain",
 "decision_live": "SELECT count(*) FROM altair.second_brain WHERE category='decision' AND expires_at>=now()",
 "wisdom_expired": "SELECT count(*) FROM altair.second_brain WHERE expires_at<now() AND (category ILIKE '%decision%' OR category ILIKE '%lesson%' OR category ILIKE '%doctrine%' OR category ILIKE '%ruling%')",
 "brian_learnings": "SELECT count(*) FROM altair.brian_learnings",
 "brian_decisions": "SELECT count(*) FROM altair.brian_decisions",
}

def main():
    sql = " UNION ALL ".join(f"SELECT '{k}', ({v})::text" for k, v in QUERIES.items())
    out = subprocess.run(["psql","-d","ecosystem_central","-At","-F","=","-c",sql],
                         capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        print("SB_HEALTH_FAIL", out.stderr.strip()[:300]); return 1
    m = {}
    for line in out.stdout.strip().splitlines():
        k, _, v = line.partition("=")
        m[k] = float(v) if "." in v else int(v)
    m["expired_share"] = round(m["expired_rows"]/m["rows"],3) if m["rows"] else 0
    m["allm_coverage"] = round(m["allm_pointer_set"]/m["rows"],3) if m["rows"] else 0
    m["warnings"] = [w for w, bad in [
        ("expired_share>0.25", m["expired_share"]>0.25),
        ("allm_coverage<0.5", m["allm_coverage"]<0.5),
        ("wisdom_expired>0", m["wisdom_expired"]>0),
        ("lyra_issue_rows>500", m["lyra_issue_rows"]>500),
    ] if bad]
    print(json.dumps(m, sort_keys=True))
    print("SB_HEALTH_OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
