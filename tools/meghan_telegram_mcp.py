#!/usr/bin/env python3
"""Meghan CEO Telegram narrow-door MCP server.

Brian rulings, 2026-12-16:
- Telegram Meghan figures out, from Brian's conversation with her, what she
  needs and asks Altair and/or Spencer for it.
- Read-only lookup doors support her understanding; they do not let her
  execute, scan system health, or act outward.
- Seed/example/reference/scenario/target numbers are never actuals.

This process is the only code path behind the Telegram tools. It exposes
seven tools and nothing else:
  atlas_lookup, second_brain_search, anythingllm_search,
  calendar_talklist, income_scorecard, meghan_ask_create,
  meghan_ask_status.

There is deliberately no shell, file, browser, message-send, purchase,
publish, contact, credential, or direct-SQL tool here. The only write is
meghan_ask_create, which creates a gated ask/request (Atlas node + PM
step(s) + second-brain row + Intel Bridge capture + Lyra clerk pulse).
It never executes the requested work.
"""

import hashlib
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Chicago")
ALLM_DB = os.path.expanduser("~/anything-llm/server/storage/anythingllm.db")
ALLM_DOCS = os.path.expanduser("~/anything-llm/storage/documents")
ALLOWED_WORKSPACES = {
    "campaignsdesk", "successbrian-os", "business-goals",
    "ai-bubble-crash", "us-politics", "scattered-second-brain",
}
OWNERS = {"altair", "spencer", "both"}
LABELS = {"actual", "forecast", "seed", "example", "reference",
          "stale", "unknown"}


def now_iso():
    return datetime.now(TZ).isoformat(timespec="seconds")


def envelope(source, label, data, ids=None):
    if label not in LABELS:
        label = "unknown"
    return {
        "source": source,
        "as_of": now_iso(),
        "timezone": "America/Chicago",
        "status_label": label,
        "ids": ids or [],
        "data": data,
        "guardrail": ("Seed/example/reference/scenario/target values are "
                      "not actual sales, inventory, or revenue."),
    }


def connect(readonly=True):
    import psycopg2
    from psycopg2.extras import RealDictCursor
    conn = psycopg2.connect(dbname="ecosystem_central",
                            user="successbrian",
                            cursor_factory=RealDictCursor)
    conn.set_session(readonly=readonly, autocommit=readonly)
    return conn


def clean_text(value, limit=4000):
    return str(value or "").strip()[:limit]


def clamp_limit(value, default=8, maximum=20):
    try:
        return max(1, min(int(value), maximum))
    except Exception:
        return default


def label_from_text(*parts):
    text = " ".join(str(p or "") for p in parts).lower()
    if "seed_example" in text or re.search(r"\bseed\b", text):
        return "seed"
    if re.search(r"\bexample\b", text):
        return "example"
    if re.search(r"\b(reference|catalog|typical market price)\b", text):
        return "reference"
    if re.search(r"\b(scenario|forecast|target|goal pace|assum)", text):
        return "forecast"
    return "unknown"


def atlas_lookup(args):
    query = clean_text(args.get("query"), 300)
    node_key = clean_text(args.get("node_key"), 300)
    limit = clamp_limit(args.get("limit"), 8, 20)
    if not query and not node_key:
        raise ValueError("query or node_key is required")
    conn = connect(readonly=True)
    try:
        cur = conn.cursor()
        if node_key:
            cur.execute(
                """SELECT id,node_key,node_type,name,status,summary,
                          details,created_at,updated_at
                   FROM atlas.nodes WHERE node_key=%s""", (node_key,))
        else:
            like = "%" + query.replace("%", "") + "%"
            cur.execute(
                """SELECT id,node_key,node_type,name,status,summary,
                          details,created_at,updated_at
                   FROM atlas.nodes
                   WHERE node_key ILIKE %s OR name ILIKE %s
                      OR coalesce(summary,'') ILIKE %s
                   ORDER BY updated_at DESC LIMIT %s""",
                (like, like, like, limit))
        nodes = []
        for row in cur.fetchall():
            item = dict(row)
            for field in ("created_at", "updated_at"):
                if item.get(field):
                    item[field] = item[field].astimezone(TZ).isoformat()
            item["status_label"] = "actual"
            item["source"] = "atlas.nodes"
            nodes.append(item)
        edges = []
        if nodes:
            keys = [n["node_key"] for n in nodes]
            cur.execute(
                """SELECT id,edge_type,from_node,to_node,notes,created_at
                   FROM atlas.edges
                   WHERE from_node=ANY(%s) OR to_node=ANY(%s)
                   ORDER BY id DESC LIMIT 40""", (keys, keys))
            for row in cur.fetchall():
                item = dict(row)
                if item.get("created_at"):
                    item["created_at"] = item["created_at"].astimezone(TZ).isoformat()
                item["status_label"] = "actual"
                item["source"] = "atlas.edges"
                edges.append(item)
        return envelope("atlas.nodes+atlas.edges", "actual",
                        {"nodes": nodes, "edges": edges},
                        [n["id"] for n in nodes])
    finally:
        conn.close()


def second_brain_search(args):
    query = clean_text(args.get("query"), 300)
    limit = clamp_limit(args.get("limit"), 8, 20)
    if not query:
        raise ValueError("query is required")
    terms = [t for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]{2,}", query)][:6]
    if not terms:
        terms = [query]
    conn = connect(readonly=True)
    try:
        cur = conn.cursor()
        clauses = []
        params = []
        score_parts = []
        for term in terms:
            like = "%" + term.replace("%", "") + "%"
            clauses.append("(topic ILIKE %s OR content ILIKE %s OR "
                           "category ILIKE %s OR source ILIKE %s)")
            params.extend([like] * 4)
            score_parts.append(
                "(CASE WHEN topic ILIKE %s THEN 3 ELSE 0 END + "
                "CASE WHEN content ILIKE %s THEN 1 ELSE 0 END)")
            params.extend([like, like])
        # Score params are bound in SELECT before WHERE params in SQL text,
        # so rebuild in textual order.
        score_params = []
        where_params = []
        for term in terms:
            like = "%" + term.replace("%", "") + "%"
            score_params.extend([like, like])
            where_params.extend([like] * 4)
        cur.execute(
            """SELECT id,topic,category,left(content,1200) AS content,
                      confidence,source,verification,created_at,updated_at,
                      expires_at,tags,
                      (%s) AS match_score
               FROM altair.second_brain
               WHERE %s
               ORDER BY match_score DESC,updated_at DESC LIMIT %%s""" % (
                " + ".join(score_parts), " OR ".join(clauses)),
            score_params + where_params + [limit])
        rows = []
        for row in cur.fetchall():
            item = dict(row)
            for field in ("created_at", "updated_at", "expires_at"):
                if item.get(field):
                    item[field] = item[field].astimezone(TZ).isoformat()
            expired = bool(row.get("expires_at") and
                           row["expires_at"] < datetime.now(timezone.utc))
            item["content_label"] = label_from_text(
                item.get("topic"), item.get("category"),
                item.get("content"), item.get("source"))
            item["status_label"] = "stale" if expired else "actual"
            item["record_source"] = item.pop("source")
            item["source"] = "altair.second_brain"
            rows.append(item)
        return envelope("altair.second_brain",
                        "actual" if rows else "unknown", {"rows": rows},
                        [r["id"] for r in rows])
    finally:
        conn.close()


def anythingllm_search(args):
    query = clean_text(args.get("query"), 300)
    workspace = clean_text(args.get("workspace") or "campaignsdesk", 100)
    limit = clamp_limit(args.get("limit"), 8, 20)
    if not query:
        raise ValueError("query is required")
    if workspace not in ALLOWED_WORKSPACES:
        raise ValueError("workspace is not on Meghan's read allowlist: "
                         + ", ".join(sorted(ALLOWED_WORKSPACES)))
    terms = [t.lower() for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]{2,}",
                                           query)][:8]
    if not terms:
        terms = [query.lower()]
    db = sqlite3.connect("file:%s?mode=ro&immutable=1" % ALLM_DB, uri=True)
    try:
        docs = db.execute(
            """SELECT wd.id,wd.filename,wd.docpath,wd.createdAt,
                      wd.lastUpdatedAt,w.slug,w.name
               FROM workspace_documents wd
               JOIN workspaces w ON w.id=wd.workspaceId
               WHERE w.slug=? ORDER BY wd.id DESC LIMIT 500""",
            (workspace,)).fetchall()
    finally:
        db.close()
    hits = []
    for doc_id, filename, docpath, created_ms, updated_ms, slug, ws_name in docs:
        path = os.path.join(ALLM_DOCS, docpath or "")
        # docpath comes from AnythingLLM's own index; keep reads inside
        # the document store regardless.
        if os.path.commonpath([os.path.abspath(path),
                               os.path.abspath(ALLM_DOCS)]) != os.path.abspath(ALLM_DOCS):
            continue
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                payload = json.load(fh)
            text = payload.get("pageContent") or payload.get("content") or ""
        except Exception:
            continue
        haystack = (filename + "\n" + text).lower()
        score = sum(haystack.count(term) for term in terms)
        if score <= 0:
            continue
        pos = min([haystack.find(t) for t in terms if haystack.find(t) >= 0]
                  or [0])
        snippet = " ".join(text[max(0, pos - 220):pos + 700].split())
        created = (datetime.fromtimestamp(created_ms / 1000, TZ).isoformat()
                   if created_ms else None)
        updated = (datetime.fromtimestamp(updated_ms / 1000, TZ).isoformat()
                   if updated_ms else None)
        hits.append({
            "id": doc_id, "workspace": slug, "workspace_name": ws_name,
            "filename": filename, "docpath": docpath,
            "created_at": created, "updated_at": updated,
            "score": score, "snippet": snippet,
            "source": "AnythingLLM workspace_documents + document store",
            "status_label": "actual",
            "content_label": label_from_text(filename, snippet),
        })
        if len(hits) >= limit * 4:
            break
    hits.sort(key=lambda h: (-h["score"], -(h["id"] or 0)))
    hits = hits[:limit]
    return envelope("AnythingLLM:%s" % workspace,
                    "actual" if hits else "unknown",
                    {"workspace": workspace, "documents": hits,
                     "search_method": "read-only document-store text search; "
                                      "AnythingLLM API key door returned 403 "
                                      "when checked 2026-12-16"},
                    [h["id"] for h in hits])


def calendar_talklist(args):
    days = clamp_limit(args.get("days"), 14, 45)
    conn = connect(readonly=True)
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT id,title,event_date,end_date,event_type,status,
                      is_hard_date,notes
               FROM successbrian_os.life_calendar
               WHERE event_date >= now() - interval '1 day'
                 AND event_date < now() + (%s || ' days')::interval
               ORDER BY event_date LIMIT 60""", (str(days),))
        calendar = []
        for row in cur.fetchall():
            item = dict(row)
            for field in ("event_date", "end_date"):
                if item.get(field):
                    item[field] = item[field].astimezone(TZ).isoformat()
            item["source"] = "successbrian_os.life_calendar"
            item["status_label"] = "actual"
            calendar.append(item)
        cur.execute(
            """SELECT id,title,priority,status,
                      payload->>'tonight' AS tonight,
                      payload->>'deadline' AS deadline,
                      coalesce(payload->>'finish_condition',
                               payload->>'needs_from_brian') AS next_action,
                      updated_at
               FROM successbrian_os.pm_steps
               WHERE status='held_brian'
               ORDER BY priority DESC,id LIMIT 80""")
        talk = []
        for row in cur.fetchall():
            item = dict(row)
            if item.get("updated_at"):
                item["updated_at"] = item["updated_at"].astimezone(TZ).isoformat()
            item["source"] = "successbrian_os.pm_steps held_brian"
            item["status_label"] = "actual"
            talk.append(item)
        return envelope(
            "life_calendar + pm_steps held_brian (one talk list)", "actual",
            {"calendar_days": days, "calendar": calendar,
             "talk_list": talk,
             "talk_list_rule": "Item number = permanent PM step id; "
                               "never renumber."},
            [c["id"] for c in calendar] + [t["id"] for t in talk])
    finally:
        conn.close()


def income_scorecard(args):
    conn = connect(readonly=True)
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT id,name,type,category,status,priority,
                      monthly_value_usd,actual_monthly_usd,value_basis,
                      value_confidence,value_scenario,next_action,is_rollup,
                      last_valued_at,updated_at
               FROM successbrian_os.income_streams
               ORDER BY priority DESC NULLS LAST,id""")
        streams = []
        totals = {"actual_monthly_usd": 0.0, "forecast_monthly_usd": 0.0,
                  "unknown_count": 0, "stale_count": 0}
        cutoff = datetime.now(timezone.utc) - timedelta(days=45)
        for row in cur.fetchall():
            item = dict(row)
            for field in ("monthly_value_usd", "actual_monthly_usd"):
                if item.get(field) is not None:
                    item[field] = float(item[field])
            stale = bool(item.get("last_valued_at") and
                         item["last_valued_at"] < cutoff)
            if item.get("actual_monthly_usd") is not None:
                label = "actual"
                if not item.get("is_rollup") and item.get("status") != "rejected":
                    totals["actual_monthly_usd"] += item["actual_monthly_usd"]
            elif item.get("monthly_value_usd") is not None:
                label = label_from_text(item.get("value_basis"),
                                        item.get("value_scenario"))
                if label == "unknown":
                    label = "forecast"
                if not item.get("is_rollup") and item.get("status") != "rejected":
                    totals["forecast_monthly_usd"] += item["monthly_value_usd"]
            else:
                label = "unknown"
                totals["unknown_count"] += 1
            if stale:
                totals["stale_count"] += 1
            item["status_label"] = label
            item["stale"] = stale
            item["source"] = "successbrian_os.income_streams"
            for field in ("last_valued_at", "updated_at"):
                if item.get(field):
                    item[field] = item[field].astimezone(TZ).isoformat()
            streams.append(item)
        cur.execute(
            """SELECT record_status,count(*) AS n,
                      coalesce(sum(amount),0) AS amount
               FROM public.money_flow GROUP BY record_status""")
        money_flow = []
        for row in cur.fetchall():
            item = dict(row)
            item["amount"] = float(item["amount"])
            item["status_label"] = ("seed" if "seed" in
                                    str(item["record_status"]) else "unknown")
            item["meaning"] = ("seed/example only; NOT sales or revenue"
                               if item["status_label"] == "seed"
                               else "unverified until record_status proves it")
            item["source"] = "public.money_flow"
            money_flow.append(item)
        cur.execute(
            """SELECT count(*) AS n,coalesce(sum(amount),0) AS amount
               FROM public.vw_money_flow_verified""")
        verified = dict(cur.fetchone())
        verified["amount"] = float(verified["amount"])
        verified["status_label"] = "actual"
        verified["source"] = "public.vw_money_flow_verified"
        verified["meaning"] = ("verified revenue rows only; zero rows means "
                               "no verified revenue on record")
        return envelope(
            "income_streams + money_flow guardrail", "actual",
            {"totals": totals, "streams": streams,
             "money_flow_by_record_status": money_flow,
             "verified_revenue": verified},
            [s["id"] for s in streams])
    finally:
        conn.close()


def _ask_payload(args, dedupe):
    return {
        "kind": "meghan_ask",
        "schema_version": 1,
        "dedupe_key": dedupe,
        "owner": args["owner"],
        "need": args["need"],
        "why": args["why"],
        "atlas_goal_or_project": args.get("atlas_goal_or_project") or None,
        "brian_quote_or_conversation_ref":
            args.get("brian_quote_or_conversation_ref") or None,
        "evidence_already_seen": args.get("evidence_already_seen") or [],
        "exact_deliverable": args["exact_deliverable"],
        "decision_unlocked": args["decision_unlocked"],
        "deadline_or_trigger": args.get("deadline_or_trigger") or None,
        "proof_required": args["proof_required"],
        "status": "queued",
        "return_path": ("Result returns to Meghan's table/Telegram thread; "
                        "Meghan decides; outcome writes back to second "
                        "brain and Atlas."),
        "guardrails": [
            "Ask/request only; no direct execution by Meghan.",
            "No send/buy/publish/contact/spend/deploy without Brian's "
            "explicit go for that action.",
            "Seed/example/reference/scenario/target numbers are never "
            "actuals.",
            "System health routes to Lyra, not Meghan.",
        ],
        "created_via": "meghan_telegram_mcp.meghan_ask_create",
        "created_at": now_iso(),
    }


def meghan_ask_create(args):
    owner = clean_text(args.get("owner"), 20).lower()
    if owner not in OWNERS:
        raise ValueError("owner must be altair, spencer, or both")
    required = ["need", "why", "exact_deliverable", "decision_unlocked",
                "proof_required"]
    clean = {"owner": owner}
    for field in required:
        clean[field] = clean_text(args.get(field), 3000)
        if not clean[field]:
            raise ValueError(field + " is required")
    for field in ("atlas_goal_or_project",
                  "brian_quote_or_conversation_ref",
                  "deadline_or_trigger"):
        clean[field] = clean_text(args.get(field), 2000)
    evidence = args.get("evidence_already_seen") or []
    if isinstance(evidence, str):
        evidence = [evidence]
    clean["evidence_already_seen"] = [clean_text(e, 1000)
                                      for e in evidence[:12]]
    dedupe_src = "|".join([
        owner, clean["need"].lower(), clean["atlas_goal_or_project"].lower(),
        clean["brian_quote_or_conversation_ref"].lower(),
        clean["exact_deliverable"].lower()])
    dedupe = hashlib.sha256(dedupe_src.encode()).hexdigest()
    payload = _ask_payload(clean, dedupe)
    ask_key = "ask:meghan/" + dedupe[:16]
    owners = ["altair", "spencer"] if owner == "both" else [owner]

    conn = connect(readonly=False)
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT id,step_key,title,status,actor,payload
               FROM successbrian_os.pm_steps
               WHERE payload->>'dedupe_key'=%s
                 AND status NOT IN ('cancelled','failed')
               ORDER BY id""", (dedupe,))
        existing = [dict(r) for r in cur.fetchall()]
        if existing:
            conn.rollback()
            return envelope(
                "successbrian_os.pm_steps (dedupe hit)", "actual",
                {"created": False, "duplicate": True, "ask_key": ask_key,
                 "owner": owner, "pm_steps": [
                     {k: r[k] for k in ("id", "step_key", "title",
                                        "status", "actor")}
                     for r in existing]},
                [r["id"] for r in existing])

        cur.execute(
            """INSERT INTO atlas.nodes
                 (node_key,node_type,name,status,details,summary)
               VALUES (%s,'meghan_ask',%s,'queued',%s::jsonb,%s)
               ON CONFLICT (node_key) DO UPDATE
                 SET updated_at=now(),details=EXCLUDED.details,
                     summary=EXCLUDED.summary
               RETURNING id""",
            (ask_key, clean["need"][:240], json.dumps(payload),
             "Meghan ask to %s: %s" % (owner, clean["need"][:500])))
        atlas_id = cur.fetchone()["id"]

        def edge(frm, to, kind, notes):
            cur.execute(
                """INSERT INTO atlas.edges
                     (from_node,to_node,edge_type,notes)
                   SELECT %s,%s,%s,%s
                   WHERE EXISTS (SELECT 1 FROM atlas.nodes
                                 WHERE node_key=%s)
                     AND EXISTS (SELECT 1 FROM atlas.nodes
                                 WHERE node_key=%s)
                     AND NOT EXISTS (SELECT 1 FROM atlas.edges
                                     WHERE from_node=%s AND to_node=%s
                                       AND edge_type=%s)
                   RETURNING id""",
                (frm, to, kind, notes, frm, to, frm, to, kind))
            row = cur.fetchone()
            return row["id"] if row else None

        edge_ids = []
        for frm, to, kind, notes in [
                ("sys:meghan", ask_key, "asks",
                 "Brian conversation -> Meghan identifies need -> ask"),
                (ask_key, "proj:meghan-wiring-atlas-calendar", "concerns",
                 "Meghan Telegram ask machinery")]:
            eid = edge(frm, to, kind, notes)
            if eid:
                edge_ids.append(eid)
        if clean["atlas_goal_or_project"]:
            eid = edge(ask_key, clean["atlas_goal_or_project"], "concerns",
                       "Atlas goal/project named in Meghan ask")
            if eid:
                edge_ids.append(eid)
        if "altair" in owners:
            eid = edge(ask_key, "sys:altair", "routed-to",
                       "Altair: operations/daily movement/desk coordination")
            if eid:
                edge_ids.append(eid)

        pm_steps = []
        for actor in owners:
            step_key = "meghan-ask-%s-%s" % (dedupe[:12], actor)
            title = "Meghan ask -> %s: %s" % (actor, clean["need"][:180])
            step_payload = dict(payload)
            step_payload["atlas_node_id"] = atlas_id
            step_payload["atlas_node_key"] = ask_key
            step_payload["routed_actor"] = actor
            cur.execute(
                """INSERT INTO successbrian_os.pm_steps
                     (step_key,title,kind,source,origin,status,priority,
                      actor,location,payload)
                   VALUES (%s,%s,'task','meghan-telegram',
                           'ecosystem','queued',80,%s,'alpha',
                           %s::jsonb)
                   ON CONFLICT (step_key) DO UPDATE
                     SET updated_at=now()
                   RETURNING id,step_key,status,actor""",
                (step_key, title, actor, json.dumps(step_payload)))
            pm_steps.append(dict(cur.fetchone()))

        content = (
            "Meghan ask %s routed to %s. Need: %s Why: %s "
            "Deliverable: %s Decision unlocked: %s Proof required: %s "
            "Atlas: %s PM steps: %s. Ask/request only; no execution, "
            "no outward action. Seed/reference/scenario numbers are "
            "not actuals." % (
                ask_key, owner, clean["need"], clean["why"],
                clean["exact_deliverable"], clean["decision_unlocked"],
                clean["proof_required"], atlas_id,
                [s["id"] for s in pm_steps]))
        cur.execute(
            """INSERT INTO altair.second_brain
                 (topic,category,content,confidence,source,verification,
                  expires_at,tags)
               VALUES (%s,'meghan_ask',%s,'high','meghan-telegram',
                       %s,now()+interval '3650 days',
                       ARRAY['meghan','telegram','ask',%s])
               RETURNING id""",
            ("Meghan ask: " + clean["need"][:180], content,
             "meghan_telegram_mcp read-back atlas=%s pm=%s" % (
                 atlas_id, [s["id"] for s in pm_steps]), owner))
        second_brain_id = cur.fetchone()["id"]

        cur.execute(
            """INSERT INTO atlas.scattered_captures
                 (title,raw_text,context,status,workspace_slug,depth)
               VALUES (%s,%s,%s,'triaged','successbrian-os','team_working')
               RETURNING id""",
            ("Meghan ask -> %s: %s" % (owner, clean["need"][:180]),
             json.dumps(payload, indent=2),
             "Brian-Meghan Telegram conversation provenance: %s; "
             "Atlas %s id %s; PM %s; second_brain %s" % (
                 clean["brian_quote_or_conversation_ref"] or "not supplied",
                 ask_key, atlas_id, [s["id"] for s in pm_steps],
                 second_brain_id)))
        capture_id = cur.fetchone()["id"]

        cur.execute(
            """INSERT INTO successbrian_os.clerk_checkins
                 (source,message,metrics)
               VALUES ('meghan-telegram-ask',%s,%s::jsonb)
               RETURNING id""",
            ("hi lyra, meghan ask routed to %s: atlas=%s pm=%s "
             "second_brain=%s capture=%s" % (
                 owner, atlas_id, [s["id"] for s in pm_steps],
                 second_brain_id, capture_id),
             json.dumps({"kind": "meghan_ask", "owner": owner,
                         "atlas_id": atlas_id,
                         "pm_step_ids": [s["id"] for s in pm_steps],
                         "second_brain_id": second_brain_id,
                         "capture_id": capture_id,
                         "dedupe_key": dedupe})))
        clerk_id = cur.fetchone()["id"]
        conn.commit()
        return envelope(
            "Atlas+PM+second_brain+capture+Lyra clerk table", "actual",
            {"created": True, "duplicate": False, "ask_key": ask_key,
             "atlas_node_id": atlas_id, "atlas_edge_ids": edge_ids,
             "owner": owner, "pm_steps": pm_steps,
             "second_brain_id": second_brain_id,
             "capture_id": capture_id, "clerk_checkin_id": clerk_id,
             "status": "queued",
             "next": "Altair/Spencer work the ask; result returns to "
                     "Meghan's table/Telegram thread for her decision."},
            [atlas_id, second_brain_id, capture_id, clerk_id] +
            [s["id"] for s in pm_steps])
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def meghan_ask_status(args):
    ask_key = clean_text(args.get("ask_key"), 200)
    query = clean_text(args.get("query"), 300)
    conn = connect(readonly=True)
    try:
        cur = conn.cursor()
        if ask_key:
            cur.execute(
                """SELECT id,step_key,title,status,actor,payload,result,
                          created_at,updated_at
                   FROM successbrian_os.pm_steps
                   WHERE payload->>'atlas_node_key'=%s ORDER BY id""",
                (ask_key,))
        else:
            like = "%" + query.replace("%", "") + "%"
            cur.execute(
                """SELECT id,step_key,title,status,actor,payload,result,
                          created_at,updated_at
                   FROM successbrian_os.pm_steps
                   WHERE payload->>'kind'='meghan_ask'
                     AND (title ILIKE %s OR payload::text ILIKE %s)
                   ORDER BY id DESC LIMIT 20""", (like, like))
        rows = []
        for row in cur.fetchall():
            item = dict(row)
            for field in ("created_at", "updated_at"):
                if item.get(field):
                    item[field] = item[field].astimezone(TZ).isoformat()
            item["source"] = "successbrian_os.pm_steps"
            item["status_label"] = "actual"
            rows.append(item)
        return envelope("successbrian_os.pm_steps", "actual",
                        {"asks": rows}, [r["id"] for r in rows])
    finally:
        conn.close()


TOOLS = {
    "atlas_lookup": {
        "description": ("Read-only Atlas goal/project/task/gate lookup. "
                        "Returns source, timestamp, status label, IDs. "
                        "Use to understand; ask Altair/Spencer for work."),
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string"},
            "node_key": {"type": "string"},
            "limit": {"type": "integer", "minimum": 1, "maximum": 20}}},
        "fn": atlas_lookup},
    "second_brain_search": {
        "description": ("Read-only altair.second_brain search. Returns "
                        "source, timestamp, status label, row IDs."),
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string"},
            "limit": {"type": "integer", "minimum": 1, "maximum": 20}},
            "required": ["query"]},
        "fn": second_brain_search},
    "anythingllm_search": {
        "description": ("Read-only AnythingLLM document search in an "
                        "allowlisted workspace. Returns source, "
                        "timestamp, status label, document IDs."),
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string"},
            "workspace": {"type": "string",
                          "enum": sorted(ALLOWED_WORKSPACES)},
            "limit": {"type": "integer", "minimum": 1, "maximum": 20}},
            "required": ["query"]},
        "fn": anythingllm_search},
    "calendar_talklist": {
        "description": ("Read-only Brian calendar plus the one canonical "
                        "talk list. Talk-list item number = PM step id."),
        "inputSchema": {"type": "object", "properties": {
            "days": {"type": "integer", "minimum": 1, "maximum": 45}}},
        "fn": calendar_talklist},
    "income_scorecard": {
        "description": ("Read-only income scorecard separating actual, "
                        "forecast/scenario, seed/example/reference, "
                        "stale, and unknown. Seed money_flow is never "
                        "revenue."),
        "inputSchema": {"type": "object", "properties": {}},
        "fn": income_scorecard},
    "meghan_ask_create": {
        "description": ("PRIMARY Telegram behavior: from Brian's "
                        "conversation, identify the decision/need/"
                        "missing evidence and create a structured ask "
                        "to Altair (operations), Spencer (architecture/"
                        "deep dig/verification/wiring), or both. Lands "
                        "in Atlas/PM/second brain/capture/Lyra table, "
                        "deduped. Request only; never executes work or "
                        "acts outward."),
        "inputSchema": {"type": "object", "properties": {
            "owner": {"type": "string", "enum": ["altair", "spencer",
                                                 "both"]},
            "need": {"type": "string"},
            "why": {"type": "string"},
            "atlas_goal_or_project": {"type": "string"},
            "brian_quote_or_conversation_ref": {"type": "string"},
            "evidence_already_seen": {"type": "array",
                                      "items": {"type": "string"}},
            "exact_deliverable": {"type": "string"},
            "decision_unlocked": {"type": "string"},
            "deadline_or_trigger": {"type": "string"},
            "proof_required": {"type": "string"}},
            "required": ["owner", "need", "why", "exact_deliverable",
                         "decision_unlocked", "proof_required"]},
        "fn": meghan_ask_create},
    "meghan_ask_status": {
        "description": ("Read status/result of Meghan asks by ask_key "
                        "or search text."),
        "inputSchema": {"type": "object", "properties": {
            "ask_key": {"type": "string"}, "query": {"type": "string"}}},
        "fn": meghan_ask_status},
}


def send(obj):
    sys.stdout.write(json.dumps(obj, default=str) + "\n")
    sys.stdout.flush()


def handle(req):
    method = req.get("method")
    rid = req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "meghan-doors", "version": "1.0.0"}}}
    if method in ("notifications/initialized", "notifications/cancelled"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": [
            {"name": name, "description": spec["description"],
             "inputSchema": spec["inputSchema"]}
            for name, spec in TOOLS.items()]}}
    if method == "tools/call":
        params = req.get("params") or {}
        name = params.get("name")
        args = params.get("arguments") or {}
        if name not in TOOLS:
            result = envelope("meghan-doors", "unknown",
                              {"error": "tool not allowed: %s" % name,
                               "allowed_tools": sorted(TOOLS)})
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text",
                             "text": json.dumps(result, default=str)}],
                "isError": True}}
        try:
            result = TOOLS[name]["fn"](args)
            is_error = False
        except Exception as exc:
            result = envelope("meghan-doors", "unknown",
                              {"error": "%s: %s" % (type(exc).__name__, exc)})
            is_error = True
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "content": [{"type": "text",
                         "text": json.dumps(result, default=str)}],
            "isError": is_error}}
    if rid is not None:
        return {"jsonrpc": "2.0", "id": rid, "error": {
            "code": -32601, "message": "method not found: %s" % method}}
    return None


def selftest():
    assert set(TOOLS) == {
        "atlas_lookup", "second_brain_search", "anythingllm_search",
        "calendar_talklist", "income_scorecard", "meghan_ask_create",
        "meghan_ask_status"}
    denied = {"exec", "shell", "write", "edit", "browser", "message",
              "send", "buy", "publish", "contact", "sql"}
    assert not (set(TOOLS) & denied)
    assert label_from_text("seed_example_unverified") == "seed"
    assert label_from_text("scenario: 100 members") == "forecast"
    print("MEGHAN_TELEGRAM_MCP_SELFTEST_OK tools=%d" % len(TOOLS))
    return 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if "--call" in sys.argv:
        idx = sys.argv.index("--call")
        name = sys.argv[idx + 1]
        args = json.loads(sys.argv[idx + 2]) if len(sys.argv) > idx + 2 else {}
        print(json.dumps(TOOLS[name]["fn"](args), indent=2, default=str))
        return 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            response = handle(json.loads(line))
        except Exception as exc:
            response = {"jsonrpc": "2.0", "id": None, "error": {
                "code": -32700, "message": str(exc)}}
        if response is not None:
            send(response)
    return 0


if __name__ == "__main__":
    sys.exit(main())
