#!/usr/bin/env python3
"""content_finance.py - B56 piece 17 (content-system s7 finance door).

Spec CONTENT_SYSTEM_SPEC.md s7 (Revenue) + piece 10/14 gaps:
public.content_finance exists (cost attribution join:
content_idea_id -> public.content_ideas, campaign_id ->
public.content_campaigns) but held 0 rows and no door existed to
fill it except hand SQL. This piece is that door, desk-driven:

  --report (default)  finance rows by category/payment_status,
                      totals per currency, ideas/campaigns counts,
                      ideas with no finance row named as a gap
  --record --idea ID --category CAT --amount N
           [--campaign ID] [--currency USD] [--vendor NAME]
           [--invoice-ref REF] [--invoice-date YYYY-MM-DD]
           [--payment-status pending|paid|reimbursed|cancelled]
           [--notes TEXT] [--go]
                      dry-run by default; --go inserts exactly one
                      cost row and reads it back. Refuses: unknown
                      idea/campaign, category outside the table
                      CHECK list, amount <= 0 or unparseable,
                      bad currency/date/payment_status, and a
                      duplicate (idea, invoice_ref) pair.
  --check             machinery guard: report queryable, gaps named
                      (empty finance is a desk gap, not a
                      machinery failure - same rule as piece 10/14)
  --selftest          pure record-decision fixtures, no I/O

Honesty rules: the tool never invents an amount, category, or
vendor, and never bulk-records - what a piece of content cost is
desk-supplied fact, one row at a time. content_finance is the
attribution join, never a second ledger: revenue stays recorded
once in SuccessBrian OS (money_flow / income_streams), per spec s7.
Note the FK target is public.content_ideas (110 suggested), NOT
campaignsdesk.article_ideas - the two idea surfaces are the piece
15 reconciliation gap, named here, not silently bridged.
"""
import json
import re
import subprocess
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

DB = ["psql", "-d", "ecosystem_central", "-At", "-v", "ON_ERROR_STOP=1"]

CATEGORIES = [
    "writer_fee", "editor_fee", "designer_fee", "video_editor_fee",
    "voiceover_fee", "music_license", "stock_footage", "stock_images",
    "tools_software", "ads_spend", "sponsor_fee", "equipment_rental",
    "travel", "contractor", "employee_time", "overhead", "other",
]
PAYMENT_STATUSES = ["pending", "paid", "reimbursed", "cancelled"]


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
        "'category', cost_category, 'status', payment_status, "
        "'currency', currency, 'n', n, 'total', total)), '[]') from ("
        "select cost_category, payment_status, currency, count(*) n, "
        "sum(amount) total from public.content_finance "
        "group by cost_category, payment_status, currency) x")
    counts = run(
        "select (select count(*) from public.content_finance), "
        "(select count(*) from public.content_ideas), "
        "(select count(distinct content_idea_id) "
        " from public.content_finance), "
        "(select count(*) from public.content_campaigns), "
        "(select count(*) from campaignsdesk.article_ideas)")
    c = [int(x) for x in counts[0].split("|")]
    return {"groups": json.loads(rows[0]) if rows else [],
            "finance_rows": c[0], "content_ideas": c[1],
            "ideas_with_finance": c[2], "content_campaigns": c[3],
            "article_ideas": c[4]}


def summarize(data):
    gaps = []
    if data["finance_rows"] == 0:
        gaps.append(
            f"content_finance 0 rows - no content cost recorded yet; "
            f"desk records via --record, tool never invents amounts")
    uncovered = data["content_ideas"] - data["ideas_with_finance"]
    if uncovered and data["finance_rows"]:
        gaps.append(
            f"{uncovered}/{data['content_ideas']} public.content_ideas "
            f"have no finance row (unmeasured cost, not zero cost)")
    gaps.append(
        f"idea surfaces unbridged: public.content_ideas="
        f"{data['content_ideas']} (finance FK target) vs "
        f"campaignsdesk.article_ideas={data['article_ideas']} "
        f"(piece 15 reconciliation, desk decides)")
    return {**data, "gaps": gaps}


def record_decision(idea_exists, campaign_exists, category, amount,
                    currency, payment_status, invoice_date, duplicate):
    """Pure: returns (action, reason). campaign_exists None = not given."""
    if not idea_exists:
        return ("refuse", "unknown content_idea id")
    if campaign_exists is False:
        return ("refuse", "unknown content_campaign id")
    if category not in CATEGORIES:
        return ("refuse", f"category {category!r} not in CHECK list")
    try:
        amt = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        return ("refuse", f"amount {amount!r} unparseable")
    if amt <= 0:
        return ("refuse", "amount must be > 0 (costs only; revenue "
                           "lives in money_flow, spec s7)")
    if not re.fullmatch(r"[A-Z]{3}", currency or ""):
        return ("refuse", f"currency {currency!r} not a 3-letter code")
    if payment_status not in PAYMENT_STATUSES:
        return ("refuse", f"payment_status {payment_status!r} invalid")
    if invoice_date:
        try:
            date.fromisoformat(invoice_date)
        except ValueError:
            return ("refuse", f"invoice_date {invoice_date!r} not ISO date")
    if duplicate:
        return ("refuse", "duplicate (idea, invoice_ref) already recorded")
    return ("record", "valid cost row")


def _opt(argv, flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def do_record(argv):
    idea = _opt(argv, "--idea")
    category = _opt(argv, "--category", "")
    amount = _opt(argv, "--amount", "")
    campaign = _opt(argv, "--campaign")
    currency = _opt(argv, "--currency", "USD")
    vendor = _opt(argv, "--vendor")
    invoice_ref = _opt(argv, "--invoice-ref")
    invoice_date = _opt(argv, "--invoice-date")
    payment_status = _opt(argv, "--payment-status", "pending")
    notes = _opt(argv, "--notes")
    go = "--go" in argv
    try:
        idea_id = int(idea)
        campaign_id = int(campaign) if campaign else None
    except (TypeError, ValueError):
        print("refuse: --idea/--campaign must be integer ids")
        return 1
    idea_exists = bool(run(
        f"select 1 from public.content_ideas where id={idea_id}"))
    campaign_exists = None
    if campaign_id is not None:
        campaign_exists = bool(run(
            f"select 1 from public.content_campaigns "
            f"where id={campaign_id}"))
    duplicate = False
    if invoice_ref:
        duplicate = bool(run(
            f"select 1 from public.content_finance "
            f"where content_idea_id={idea_id} "
            f"and invoice_ref='{esc(invoice_ref)}'"))
    action, reason = record_decision(
        idea_exists, campaign_exists, category, amount, currency,
        payment_status, invoice_date, duplicate)
    print(f"record idea={idea_id} category={category!r} "
          f"amount={amount!r} {currency} campaign={campaign_id} "
          f"action={action} ({reason})")
    if action == "refuse":
        return 1
    if not go:
        print("dry-run only; re-run with --go to write")
        return 0
    cols = ["content_idea_id", "cost_category", "amount", "currency",
            "payment_status"]
    vals = [str(idea_id), f"'{esc(category)}'",
            str(Decimal(str(amount))), f"'{esc(currency)}'",
            f"'{esc(payment_status)}'"]
    for col, val in [("campaign_id", campaign_id),
                     ("vendor_agent", vendor),
                     ("invoice_ref", invoice_ref),
                     ("invoice_date", invoice_date),
                     ("notes", notes)]:
        if val is not None:
            cols.append(col)
            vals.append(str(val) if col == "campaign_id"
                        else f"'{esc(val)}'")
    rows = run(
        f"insert into public.content_finance ({', '.join(cols)}) "
        f"values ({', '.join(vals)}) returning id")
    new_id = int(rows[0])
    back = run(
        f"select content_idea_id||'|'||cost_category||'|'||amount "
        f"from public.content_finance where id={new_id}")
    assert back and back[0].startswith(f"{idea_id}|{category}|"), back
    print(f"RECORDED content_finance id={new_id} read-back ok: {back[0]}")
    return 0


def selftest():
    base = dict(idea_exists=True, campaign_exists=None,
                category="writer_fee", amount="25.00", currency="USD",
                payment_status="pending", invoice_date=None,
                duplicate=False)
    cases = [
        ({}, "record"),
        ({"idea_exists": False}, "refuse"),
        ({"campaign_exists": False}, "refuse"),
        ({"campaign_exists": True}, "record"),
        ({"category": "bogus"}, "refuse"),
        ({"amount": "0"}, "refuse"),
        ({"amount": "-5"}, "refuse"),
        ({"amount": "abc"}, "refuse"),
        ({"currency": "usd"}, "refuse"),
        ({"payment_status": "bogus"}, "refuse"),
        ({"invoice_date": "2026-13-40"}, "refuse"),
        ({"invoice_date": "2026-12-01"}, "record"),
        ({"duplicate": True}, "refuse"),
    ]
    for over, want in cases:
        got, _ = record_decision(**{**base, **over})
        assert got == want, (over, got, want)
    s = summarize({"groups": [], "finance_rows": 0, "content_ideas": 110,
                   "ideas_with_finance": 0, "content_campaigns": 1,
                   "article_ideas": 173})
    assert len(s["gaps"]) == 2, s["gaps"]
    print(f"CONTENT_FINANCE_SELFTEST_OK fixtures={len(cases)}")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--record" in argv:
        return do_record(argv)
    data = fetch()
    s = summarize(data)
    if "--json" in argv:
        print(json.dumps(s, indent=1, default=str))
        return 0
    print(f"CONTENT_FINANCE rows={s['finance_rows']} "
          f"content_ideas={s['content_ideas']} "
          f"ideas_with_finance={s['ideas_with_finance']} "
          f"content_campaigns={s['content_campaigns']} "
          f"article_ideas={s['article_ideas']}")
    for g in sorted(data["groups"],
                    key=lambda g: (g["category"], g["status"])):
        print(f"  {g['category']}/{g['status']}: n={g['n']} "
              f"total={g['total']} {g['currency']}")
    for gap in s["gaps"]:
        print(f"GAP {gap}")
    if "--check" in argv:
        print(f"CONTENT_FINANCE_OK gaps={len(s['gaps'])} "
              f"(named, not hidden)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
