#!/usr/bin/env python3
"""AI services funnel company-leads + funnel-state tracking (B52).

Brian's design (2026-11-21, second_brain 103641/103642): admin-pain job
postings are leads to pitch, not jobs to apply for. Chain: generate leads
-> outreach -> visit site -> request info -> per-service video -> prospect
asks for Brian's call -> form -> book time -> Wednesday call. Outcomes
framing, prices negotiable/nothing published, launch Feb-Mar 2027.
Seed: 23 leads + 6 partials gathered 2026-11-21 (AnythingLLM Career doc
88802 admin-pain-leads-2026-11-21.md), transcribed in
tools/ai_services_seed_leads.json. No scoring (Brian). Nothing here
sends, contacts, or publishes; outreach waits on Brian's master switch.
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from sbos_common import connect

SEED = Path(__file__).parent / "ai_services_seed_leads.json"
STATES = ["found","contacted","visited","watched","form","booked","called",
          "client","partial_hold","pattern_example","dead"]
STEP_FOR = {"found":1,"partial_hold":1,"pattern_example":1,"contacted":2,
            "visited":3,"watched":5,"form":7,"booked":8,"called":9,"client":9,"dead":1}
CHAIN = ["generate_leads","outreach","visit_site","request_info","watch_video",
         "request_call","form","book_time","wednesday_call"]
FUNNEL_NAME = "ai-services-funnel"

DDL = """
create table if not exists public.company_leads (
  id serial primary key,
  seed_ref text unique,
  company text,
  posting_title text,
  industry text,
  verification text not null check (verification in ('verified_live','index','partial')),
  funnel_state text not null default 'found'
    check (funnel_state in ('found','contacted','visited','watched','form',
      'booked','called','client','partial_hold','pattern_example','dead')),
  source_urls text[] not null default '{}',
  pain_phrases text[] not null default '{}',
  gap_note text,
  detail text,
  gathered_on date not null default date '2026-11-21',
  recheck_before_outreach boolean not null default true,
  source_doc text not null default 'anythingllm:career:88802 admin-pain-leads-2026-11-21.md',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now());
alter table public.funnel_entries
  add column if not exists company_lead_id integer
  references public.company_leads(id) on delete set null;
create unique index if not exists funnel_entries_funnel_company_lead_uq
  on public.funnel_entries(funnel_id, company_lead_id)
  where company_lead_id is not null;
"""

def init(cur):
    cur.execute(DDL)

def ensure_funnel(cur):
    cur.execute("select id from public.funnels where funnel_name=%s", (FUNNEL_NAME,))
    row = cur.fetchone()
    notes = ("Launch window Feb-Mar 2027 (Brian ruling 2026-11-21). Outcomes "
      "framing; prices negotiable, nothing published; one video per service "
      "(local AI servers, automations, systems building, more leads, filling "
      "appointment bookings). Blog unnamed (asset:blog/ai-services, name TBD). "
      "Positioning vs MyCo by HoneyBook (capture 4722, 2026-12-07): MyCo is a "
      "rented proprietary SaaS AI assistant for small client-based businesses; "
      "Brian's offer is owned systems built for the business (local AI, "
      "automations, systems) sold on outcomes with a Wednesday call the "
      "prospect requests and books. Outreach only on Brian's master-switch flip.")
    if row:
        fid = row[0]
        cur.execute("update public.funnels set notes=%s, updated_at=now() where id=%s",
                    (notes, fid))
    else:
        cur.execute("""insert into public.funnels
          (funnel_name,funnel_type,status,description,steps,notes,
           requires_blog_input,blog_dependency_status)
          values (%s,'ai_services','planned',%s,%s::jsonb,%s,true,'pending')
          returning id""",
          (FUNNEL_NAME,
           "Freelance AI services funnel: admin-pain posting leads -> outreach "
           "-> blog -> per-service video -> prospect requests Brian's call -> "
           "form -> book time -> Wednesday call (proj:ai-services-funnel).",
           json.dumps(CHAIN), notes))
        fid = cur.fetchone()[0]
    for i, name in enumerate(CHAIN, 1):
        cur.execute("""insert into public.funnel_steps
          (funnel_id,step_number,step_name,step_type,status)
          select %s,%s,%s,'chain','planned'
          where not exists (select 1 from public.funnel_steps
                            where funnel_id=%s and step_number=%s)""",
          (fid, i, name, fid, i))
    return fid

def seed(cur):
    fid = ensure_funnel(cur)
    leads = json.loads(SEED.read_text())
    n = 0
    for l in leads:
        state = ("partial_hold" if l["verification"] == "partial"
                 else "pattern_example" if l["seed_ref"] == "14" else "found")
        cur.execute("""insert into public.company_leads
          (seed_ref,company,posting_title,industry,verification,funnel_state,
           source_urls,pain_phrases,gap_note,detail)
          values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
          on conflict (seed_ref) do update set
            company=excluded.company, posting_title=excluded.posting_title,
            industry=excluded.industry, verification=excluded.verification,
            source_urls=excluded.source_urls,
            pain_phrases=excluded.pain_phrases, gap_note=excluded.gap_note,
            detail=excluded.detail, updated_at=now()
          returning id, funnel_state""",
          (l["seed_ref"], l["company"], l["posting_title"], l["industry"],
           l["verification"], state, l["source_urls"], l["pain_phrases"],
           l["gap_note"], l["detail"]))
        lid, cur_state = cur.fetchone()
        cur.execute("""insert into public.funnel_entries
          (funnel_id,company_lead_id,entry_point,current_step,status,notes)
          values (%s,%s,'admin_pain_posting',%s,%s,%s)
          on conflict (funnel_id,company_lead_id) where company_lead_id is not null
          do nothing""",
          (fid, lid, STEP_FOR[cur_state], cur_state,
           f"seed {l['seed_ref']} gathered 2026-11-21; re-check posting before outreach"))
        n += 1
    cur.execute("""update public.funnels set total_entries=
      (select count(*) from public.funnel_entries where funnel_id=%s),
      updated_at=now() where id=%s""", (fid, fid))
    return fid, n

def status(cur):
    cur.execute("""select f.id,f.funnel_name,f.status,
      (select count(*) from public.funnel_steps s where s.funnel_id=f.id),
      (select count(*) from public.funnel_entries e where e.funnel_id=f.id)
      from public.funnels f where f.funnel_name=%s""", (FUNNEL_NAME,))
    print("funnel:", cur.fetchone())
    cur.execute("""select funnel_state,count(*) from public.company_leads
                   group by 1 order by 1""")
    print("leads_by_state:", cur.fetchall())
    cur.execute("""select verification,count(*) from public.company_leads
                   group by 1 order by 1""")
    print("leads_by_verification:", cur.fetchall())
    cur.execute("select count(*) from public.company_leads")
    print("leads_total:", cur.fetchone()[0])

def advance(cur, seed_ref, state):
    assert state in STATES, state
    cur.execute("""update public.company_leads set funnel_state=%s,updated_at=now()
                   where seed_ref=%s returning id""", (state, seed_ref))
    row = cur.fetchone()
    if not row: raise SystemExit(f"no lead seed_ref={seed_ref}")
    cur.execute("""update public.funnel_entries set status=%s,current_step=%s,
                   updated_at=now() where company_lead_id=%s""",
                (state, STEP_FOR[state], row[0]))
    print(f"advanced seed {seed_ref} -> {state} (step {STEP_FOR[state]})")

def selftest(cur):
    checks = []
    fid, n = seed(cur); checks.append(("seed_29", n == 29))
    cur.execute("select count(*) from public.company_leads"); checks.append(("leads_29", cur.fetchone()[0] == 29))
    cur.execute("select count(*) from public.funnel_steps where funnel_id=%s", (fid,)); checks.append(("steps_9", cur.fetchone()[0] == 9))
    cur.execute("select count(*) from public.funnel_entries where funnel_id=%s and company_lead_id is not null", (fid,)); checks.append(("entries_29", cur.fetchone()[0] == 29))
    cur.execute("select count(*) from public.company_leads where verification='verified_live'"); checks.append(("verified_4", cur.fetchone()[0] == 4))
    cur.execute("select count(*) from public.company_leads where funnel_state='partial_hold'"); checks.append(("partials_6", cur.fetchone()[0] == 6))
    cur.execute("select funnel_state from public.company_leads where seed_ref='14'"); checks.append(("kilroy_pattern", cur.fetchone()[0] == "pattern_example"))
    cur.execute("select count(*) from public.company_leads where company is null"); checks.append(("unnamed_2", cur.fetchone()[0] == 2))
    # idempotency: re-seed changes no counts
    seed(cur)
    cur.execute("select count(*) from public.company_leads"); checks.append(("idempotent", cur.fetchone()[0] == 29))
    bad = [k for k, v in checks if not v]
    print("checks:", checks)
    if bad: raise SystemExit(f"SELFTEST FAIL {bad}")
    print("AI_SERVICES_FUNNEL_OK")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init","seed","status","advance","selftest"])
    ap.add_argument("args", nargs="*")
    a = ap.parse_args()
    conn = connect(); cur = conn.cursor()
    try:
        init(cur)
        if a.cmd == "seed":
            fid, n = seed(cur); print(f"seeded funnel_id={fid} leads={n}")
        elif a.cmd == "status": status(cur)
        elif a.cmd == "advance": advance(cur, a.args[0], a.args[1])
        elif a.cmd == "selftest": selftest(cur)
        conn.commit()
    except Exception:
        conn.rollback(); raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
