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
import argparse, json, os, sys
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

def winners(evaluate=True):
    """DealsDesk $/bandwidth ranking per VRAM class (Brian 2026-12-17).
    Raw winner = lowest $/GB/s; working winner = lowest among working_tier
    (CUDA/current ROCm/Arc; legacy Instinct + Maxwell excluded). Triggers:
    class winner change, $/GB/s crossing trigger threshold, >=5% price move
    vs previous snapshot. Events land in public.gpu_price_triggers and the
    brief surface tools/dealsdesk/state/gpu_winners.md."""
    conn=connect();cur=conn.cursor()
    cur.execute("SELECT component_model,vram_class,vram_gb,bandwidth_gbs,price,price_type,"
      "dollars_per_gbs,dollars_per_gb,raw_rank,working_rank,working_tier,below_trigger,"
      "trigger_dollars_per_gbs,fetched_at FROM public.dealsdesk_gpu_value "
      "ORDER BY CASE vram_class WHEN '16' THEN 1 WHEN '24' THEN 2 WHEN '32' THEN 3 ELSE 4 END,raw_rank")
    cols=[d[0] for d in cur.description]; rows=[dict(zip(cols,r)) for r in cur.fetchall()]
    for r in rows:
        for k in ("bandwidth_gbs","price","dollars_per_gbs","dollars_per_gb","trigger_dollars_per_gbs"):
            r[k]=float(r[k]) if r[k] is not None else None
        r["fetched_at"]=str(r["fetched_at"])
    classes={}
    for cls in ("16","24","32","higher"):
        cr=[r for r in rows if r["vram_class"]==cls]
        if not cr: continue
        raw=cr[0]; work=next((r for r in cr if r["working_tier"]),None)
        classes[cls]={"raw_winner":raw["component_model"],"working_winner":work["component_model"] if work else None,
          "raw_dollars_per_gbs":raw["dollars_per_gbs"],
          "working_dollars_per_gbs":work["dollars_per_gbs"] if work else None,
          "buy_trigger_met":bool(raw["below_trigger"]),
          "verdict":("winner below trigger" if raw["below_trigger"] else "neither: no card below trigger")}
    triggers=[]
    if evaluate:
        cur.execute("SELECT component_model,price,dollars_per_gbs,is_raw_winner,is_working_winner,below_trigger,vram_class FROM public.gpu_value_snapshot")
        prev={r[0]:r for r in cur.fetchall()}
        prev_raw={r[6]:m for m,r in prev.items() if r[3]}
        prev_work={r[6]:m for m,r in prev.items() if r[4]}
        def fire(tt,model,cls,detail,row):
            cur.execute("INSERT INTO public.gpu_price_triggers(trigger_type,component_model,vram_class,detail,dollars_per_gbs,price) "
              "VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING id",(tt,model,cls,detail,row["dollars_per_gbs"],row["price"]))
            if cur.fetchone(): triggers.append({"type":tt,"model":model,"class":cls,"detail":detail})
        for cls,c in classes.items():
            raw=next(r for r in rows if r["component_model"]==c["raw_winner"])
            if prev_raw.get(cls) and prev_raw[cls]!=c["raw_winner"]:
                fire("raw_winner_change",c["raw_winner"],cls,f"{cls}GB raw winner {prev_raw[cls]} -> {c['raw_winner']} at ${raw['dollars_per_gbs']}/GB/s",raw)
            work=next((r for r in rows if r["component_model"]==c["working_winner"]),None)
            if work and prev_work.get(cls) and prev_work[cls]!=c["working_winner"]:
                fire("working_winner_change",c["working_winner"],cls,f"{cls}GB working winner {prev_work[cls]} -> {c['working_winner']} at ${work['dollars_per_gbs']}/GB/s",work)
        for r in rows:
            pr=prev.get(r["component_model"])
            if pr:
                if bool(pr[5])!=bool(r["below_trigger"]):
                    fire("trigger_cross",r["component_model"],r["vram_class"],
                      f"{r['component_model']} $/GB/s {r['dollars_per_gbs']} crossed trigger {r['trigger_dollars_per_gbs']} ({'below' if r['below_trigger'] else 'above'})",r)
                if pr[1] and abs(r["price"]-float(pr[1]))/float(pr[1])*100>=5:
                    fire("price_move_5pct",r["component_model"],r["vram_class"],
                      f"{r['component_model']} price {float(pr[1]):.2f} -> {r['price']:.2f} (>=5%)",r)
        cur.execute("DELETE FROM public.gpu_value_snapshot")
        for r in rows:
            cur.execute("INSERT INTO public.gpu_value_snapshot(component_model,vram_class,price,price_type,dollars_per_gbs,dollars_per_gb,raw_rank,working_rank,is_raw_winner,is_working_winner,below_trigger) "
              "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(r["component_model"],r["vram_class"],r["price"],r["price_type"],
              r["dollars_per_gbs"],r["dollars_per_gb"],r["raw_rank"],r["working_rank"],r["raw_rank"]==1,
              bool(r["working_tier"] and r["working_rank"]==1),r["below_trigger"]))
        conn.commit()
    conn.close()
    lines=["# GPU winners by $/bandwidth (DealsDesk)","",
      "Raw = lowest $/GB/s. Working = lowest among CUDA/current-ROCm/Arc (legacy Instinct/Maxwell excluded).",
      "Price types labeled; asking is not sold. Generated by price_watch.py winners.",""]
    for cls,c in classes.items():
        lines.append(f"- **{cls}GB**: raw {c['raw_winner']} ${c['raw_dollars_per_gbs']}/GB/s; "
          f"working {c['working_winner']} ${c['working_dollars_per_gbs']}/GB/s; {c['verdict']}")
    lines += ["","| Class | Rank | Model | Price | Type | GB/s | $/GB/s | $/GB | Working | Below trigger |",
      "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['vram_class']} | {r['raw_rank']} | {r['component_model']} | ${r['price']:,.2f} | {r['price_type']} | "
          f"{r['bandwidth_gbs']:g} | {r['dollars_per_gbs']} | {r['dollars_per_gb']} | {'yes' if r['working_tier'] else 'legacy'} | {'YES' if r['below_trigger'] else 'no'} |")
    if triggers:
        lines += ["","## New triggers"]+[f"- {t['type']}: {t['detail']}" for t in triggers]
    state=os.path.expanduser("~/successbrian-os/tools/dealsdesk/state"); os.makedirs(state,exist_ok=True)
    with open(os.path.join(state,"gpu_winners.md"),"w") as fh: fh.write("\n".join(lines)+"\n")
    return {"classes":classes,"rows":rows,"triggers":triggers,"brief":"tools/dealsdesk/state/gpu_winners.md"}

def cmd_winners():
    out=winners(); print(json.dumps(out,indent=1,default=str)); return 0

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
    w=winners(evaluate=False); c=w["classes"]
    assert len(w["rows"])==19, len(w["rows"])
    assert "MI25" in c["16"]["raw_winner"], c
    assert "P40" in c["24"]["working_winner"], c
    assert "MI50" in c["32"]["raw_winner"] and "V100" in c["32"]["working_winner"], c
    assert not c["higher"]["buy_trigger_met"], c
    print("SELFTEST OK winners", json.dumps(c)); return 0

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
    elif a.cmd == "winners": sys.exit(cmd_winners())
    else: ap.print_help(); sys.exit(2)
