#!/usr/bin/env python3
"""Price watch — Brian 2026-12-17 (capture #6276).

Rules: (1) every price labeled sold/asking/observed with source+date, never
mixed in one median; asking-only components say so. (2) Cadence per
component: hot targets daily, others weekly/monthly; freshness judged per
component cadence, not a global clock. (3) Re-judge a decision only when
the price moves past threshold OR its comparison set moves; unchanged
price = decision stands.
Usage: price_watch.py status|check|selftest
       price_watch.py record --model M --type gpu --price-type sold|asking|observed
                             --median N --source SRC [--marketplace ebay]
"""
import argparse, json, sys
sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
from sbos_common import connect

def latest(cur, model, price_type=None):
    q = ("SELECT median_sold_price, price_type, marketplace, source_method, fetched_at "
         "FROM public.market_pricing WHERE component_model=%s")
    p = [model]
    if price_type:
        q += " AND price_type=%s"; p.append(price_type)
    q += " ORDER BY fetched_at DESC LIMIT 1"
    cur.execute(q, p); return cur.fetchone()

def component_status(cur, w):
    model, cadence, hot, group, thresh, judged_price = w[0], w[2], w[3], w[4], float(w[5]), w[6]
    sold, asking = latest(cur, model, "sold"), latest(cur, model, "asking")
    observed = latest(cur, model, "observed")
    # Fresh evidence beats stale: prefer sold only when sold itself is within
    # cadence; a fresh asking row (labeled asking) outranks a stale sold row.
    def _age(row):
        if not row: return None
        cur.execute("SELECT extract(epoch FROM now()-%s)/86400", (row[4],))
        return float(cur.fetchone()[0])
    # Preference within cadence: sold > direct observed > asking.
    if sold and _age(sold) <= cadence:
        best = sold
    elif observed and _age(observed) <= cadence:
        best = observed
    elif asking and _age(asking) <= cadence:
        best = asking
    else:
        best = sold or observed or asking or latest(cur, model)
    if not best:
        return {"model": model, "status": "no_data", "cadence_days": cadence}
    price, ptype, mkt, src, fetched = float(best[0]), best[1], best[2], best[3], best[4]
    cur.execute("SELECT extract(epoch FROM now()-%s)/86400", (fetched,))
    age_d = float(cur.fetchone()[0])
    fresh = age_d <= cadence
    out = {"model": model, "price": price, "price_type": ptype,
           "asking_only": sold is None, "source": src, "marketplace": mkt,
           "fetched_at": str(fetched), "age_days": round(age_d, 2),
           "cadence_days": cadence, "hot": hot,
           "status": "fresh" if fresh else "stale"}
    # change detection vs last judged + comparison set
    rejudge, why = False, []
    if judged_price is not None and float(judged_price) > 0:
        move = abs(price - float(judged_price)) / float(judged_price) * 100
        out["move_pct_since_judged"] = round(move, 2)
        if move >= thresh:
            rejudge, why = True, [f"price moved {move:.1f}% >= {thresh}%"]
    if group:
        cur.execute("SELECT component_model,last_judged_price,move_threshold_pct "
                    "FROM public.price_watch_components WHERE comparison_group=%s "
                    "AND component_model<>%s AND last_judged_price IS NOT NULL", (group, model))
        for other, oj, ot in cur.fetchall():
            ob = latest(cur, other, "sold") or latest(cur, other)
            if ob and float(oj) > 0:
                om = abs(float(ob[0]) - float(oj)) / float(oj) * 100
                if om >= float(ot):
                    rejudge = True; why.append(f"comparison {other} moved {om:.1f}%")
    out["rejudge"] = rejudge
    out["rejudge_why"] = why or (["unchanged: decision stands"] if judged_price is not None
                                 else ["never judged"])
    return out

def all_status():
    conn = connect(); cur = conn.cursor()
    cur.execute("SELECT component_model,component_type,cadence_days,hot,comparison_group,"
                "move_threshold_pct,last_judged_price FROM public.price_watch_components ORDER BY hot DESC,component_model")
    rows = [component_status(cur, w) for w in cur.fetchall()]
    conn.close(); return rows

def cmd_check():
    rows = all_status()
    stale = [r["model"] for r in rows if r["status"] != "fresh"]
    if stale:
        print("PRICE_WATCH_STALE " + ",".join(stale)); return 1
    print("PRICE_WATCH_FRESH"); return 0

def cmd_record(a):
    if a.price_type not in ("sold", "asking", "observed"):
        print("bad price_type"); return 2
    conn = connect(); cur = conn.cursor()
    detail = a.detail or json.dumps({"price_basis": a.price_type})
    cur.execute("INSERT INTO public.market_pricing(component_type,component_model,marketplace,"
                "median_sold_price,last_updated,source_method,price_type,fetched_at,detail) "
                "VALUES(%s,%s,%s,%s,now(),%s,%s,now(),%s) "
                "ON CONFLICT(component_type,component_model,marketplace,price_type) DO UPDATE SET "
                "median_sold_price=EXCLUDED.median_sold_price,last_updated=now(),"
                "source_method=EXCLUDED.source_method,fetched_at=now(),detail=EXCLUDED.detail "
                "RETURNING id",
                (a.type, a.model, a.marketplace, a.median, a.source, a.price_type, detail))
    rid = cur.fetchone()[0]
    cur.execute("INSERT INTO public.market_pricing_history(component_type,component_model,marketplace,"
                "median_sold_price,source_method,detail,observed_at,price_type) "
                "VALUES(%s,%s,%s,%s,%s,%s,now(),%s)",
                (a.type, a.model, a.marketplace, a.median, a.source, detail, a.price_type))
    cur.execute("INSERT INTO public.price_watch_components(component_model,component_type,cadence_days) "
                "VALUES(%s,%s,%s) ON CONFLICT(component_model) DO NOTHING",
                (a.model, a.type, 1 if a.hot else 7))
    conn.commit(); conn.close()
    print(f"recorded id={rid} {a.model} {a.price_type} {a.median}"); return 0

def selftest():
    rows = all_status()
    assert rows, "no watch components"
    for r in rows:
        assert r["status"] in ("fresh", "stale", "no_data"), r
        if r["status"] != "no_data":
            assert r["price_type"] in ("sold", "asking", "observed"), r
            assert "rejudge" in r, r
    v100 = [r for r in rows if "V100" in r["model"]]
    assert v100 and v100[0]["cadence_days"] == 1 and v100[0]["hot"], v100
    print("SELFTEST OK", json.dumps(rows, default=str)); return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd")
    ap.add_argument("--model"); ap.add_argument("--type", default="gpu")
    ap.add_argument("--price-type", dest="price_type"); ap.add_argument("--median", type=float)
    ap.add_argument("--source", default="manual"); ap.add_argument("--marketplace", default="ebay")
    ap.add_argument("--hot", action="store_true")
    ap.add_argument("--detail", default=None)
    a = ap.parse_args()
    if a.cmd == "status": print(json.dumps(all_status(), indent=1, default=str))
    elif a.cmd == "check": sys.exit(cmd_check())
    elif a.cmd == "record": sys.exit(cmd_record(a))
    elif a.cmd == "selftest": sys.exit(selftest())
    else: ap.print_help(); sys.exit(2)
