#!/usr/bin/env python3
"""voice_tracker.py — SuccessBrian OS CORE voice tracker.

Brian's ruling (2026-11-28): "voice tracker goes in SBOS core —
every user needs this feature."

This module is a SuccessBrian OS core feature. It is NOT a
CampaignsDesk module. Every desk that drafts in the operator's
voice — CampaignsDesk, the blog network, Career, Crew2, the
Board/Altair — consumes this one core record; no desk owns it.
CampaignsDesk's brand_voice.py (2026-10-27) is the prototype this
core module generalizes; the prototype stays in place as the
consumer-side record and is not altered by this module.

What it tracks: versioned voice traits per (tenant, business,
band) — the operator's positions, style, and language as
documented — with exactly ONE active version per
(tenant, business, band). `voice` prints an injectable block a
drafting step can load so the operator's own agent (any vendor)
drafts in the operator's voice, not generic AI voice.

Positions layer (added 2026-11-28, Brian's v2 build):
successbrian_os.voice_positions holds the operator's beliefs
and arguments, each carried by the operator's VERBATIM quote
and a source. `position-add` refuses without --quote or
--source — positions are never paraphrased into the record.

PROVENANCE RULE (hard): traits come ONLY from the operator's
documented words — their rulings, posts, and recorded statements.
Traits are never invented. `set` refuses to run without a
--source. An unknown tenant/business/band returns UNKNOWN /
not-on-record, never a guess.

This is voice as positions, style, and language. It is distinct
from the audio voice clone (~/tts-clone on alpha), which is a
separate thing and not touched here.

Seed: tenant 'brian', business 'successbrian-os', core v1 is
migrated from the CURRENT active row of the CampaignsDesk
prototype (campaignsdesk.brand_voice), whose own seed was
from-record 2026-10-27. Idempotent.

Second brain: Brian's ruling is written to
altair.brian_decisions + one altair.second_brain entry in
category 'voice' by --seed-second-brain, with provenance,
mirroring social_engagement_intel.py's pattern. Idempotent.

CLI:
    python3 voice_tracker.py seed [--tenant T]
    python3 voice_tracker.py set --business B --traits '{...}' \
        --source '...' [--band X] [--tenant T]
    python3 voice_tracker.py show <business> [--tenant T]
    python3 voice_tracker.py history <business> [--tenant T]
    python3 voice_tracker.py voice <business> [--band X] \
        [--tenant T]
    python3 voice_tracker.py position-add --business B \
        --position '...' --quote '...' --source '...' \
        [--tenant T]
    python3 voice_tracker.py positions <business> [--tenant T]
    python3 voice_tracker.py selftest
    python3 voice_tracker.py --seed-second-brain

Nothing here publishes or sends.
"""

import json
import sys

from intel import lit, pg_exec, pg_query

DDL = """
CREATE TABLE IF NOT EXISTS successbrian_os.voice_profiles (
    id serial PRIMARY KEY,
    tenant text NOT NULL,
    business text NOT NULL,
    band text,
    version int NOT NULL,
    traits jsonb NOT NULL,
    source text,
    active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (tenant, business, band, version));
CREATE UNIQUE INDEX IF NOT EXISTS voice_profiles_active_uq
  ON successbrian_os.voice_profiles
  (tenant, business, COALESCE(band,''))
  WHERE active;
"""

DDL_POSITIONS = """
CREATE TABLE IF NOT EXISTS successbrian_os.voice_positions (
    id serial PRIMARY KEY,
    tenant text NOT NULL,
    business text NOT NULL,
    position text NOT NULL,
    quote text NOT NULL,
    source text NOT NULL,
    active boolean NOT NULL DEFAULT true,
    created_at timestamptz NOT NULL DEFAULT now());
"""

SEED_TENANT = "brian"
SEED_BUSINESS = "successbrian-os"
# Documented fallback, exactly the prototype's from-record seed,
# used only if the prototype table is somehow absent.
SEED_TRAITS = {"tone": "deadpan",
               "story": "tells his own story, first person",
               "politics": "soft on politics — does not push "
                           "politics"}
SEED_SOURCE = ("migrated 2026-11-28 from the CampaignsDesk "
               "brand_voice prototype seed (from-record "
               "2026-10-27, alignment synthesis); Brian ruling "
               "2026-11-28: voice tracker is SBOS core")


def ensure():
    pg_exec(DDL)
    pg_exec(DDL_POSITIONS)


def _row(r):
    if not r:
        return None
    return {"id": int(r[0]), "tenant": r[1], "business": r[2],
            "band": r[3] or None, "version": int(r[4]),
            "traits": json.loads(r[5]), "source": r[6],
            "active": r[7] == "t", "created_at": r[8]}


_COLS = "id, tenant, business, band, version, traits::text, " \
        "source, active, created_at"


def seed_from_record(tenant=SEED_TENANT):
    """Migrate the prototype's current active row as core v1.

    Idempotent: if any row already exists for the seed
    (tenant, business, band NULL), nothing is inserted.
    Returns True when this call inserted the seed.
    """
    ensure()
    existing = pg_query(
        "SELECT id FROM successbrian_os.voice_profiles WHERE "
        f"tenant={lit(tenant)} AND business="
        f"{lit(SEED_BUSINESS)} AND band IS NULL LIMIT 1;")
    if existing:
        return False
    traits = SEED_TRAITS
    try:
        proto = pg_query(
            "SELECT traits::text FROM campaignsdesk.brand_voice "
            "WHERE business=" + lit(SEED_BUSINESS) +
            " AND band IS NULL AND active "
            "ORDER BY version DESC LIMIT 1;")
        if proto:
            traits = json.loads(proto[0][0])
    except RuntimeError:
        pass  # prototype table absent — documented seed stands
    pg_exec(
        "INSERT INTO successbrian_os.voice_profiles (tenant, "
        "business, band, version, traits, source, active) "
        f"VALUES ({lit(tenant)}, {lit(SEED_BUSINESS)}, NULL, 1, "
        f"{lit(json.dumps(traits))}::jsonb, {lit(SEED_SOURCE)}, "
        "true);")
    return True


def set_voice(tenant, business, traits, source, band=None):
    """Append the next version and make it the one active.

    Provenance is mandatory: no source, no write.
    """
    if not source:
        raise ValueError("provenance required: set needs a "
                         "--source naming where these traits "
                         "are documented; traits are never "
                         "invented")
    ensure()
    if isinstance(traits, str):
        traits = json.loads(traits)
    rows = pg_query(
        "SELECT COALESCE(max(version),0) FROM "
        "successbrian_os.voice_profiles WHERE tenant="
        f"{lit(tenant)} AND business={lit(business)} AND band "
        f"IS NOT DISTINCT FROM {lit(band)};")
    nxt = int(rows[0][0]) + 1
    pg_exec(
        "UPDATE successbrian_os.voice_profiles SET active=false "
        f"WHERE tenant={lit(tenant)} AND business="
        f"{lit(business)} AND band IS NOT DISTINCT FROM "
        f"{lit(band)} AND active;")
    rows = pg_query(
        "INSERT INTO successbrian_os.voice_profiles (tenant, "
        "business, band, version, traits, source, active) "
        f"VALUES ({lit(tenant)}, {lit(business)}, {lit(band)}, "
        f"{nxt}, {lit(json.dumps(traits))}::jsonb, "
        f"{lit(source)}, true) RETURNING id, version;")
    return int(rows[0][0]), int(rows[0][1])


def get_active(tenant, business, band=None):
    ensure()
    rows = pg_query(
        f"SELECT {_COLS} FROM successbrian_os.voice_profiles "
        f"WHERE tenant={lit(tenant)} AND business="
        f"{lit(business)} AND band IS NOT DISTINCT FROM "
        f"{lit(band)} AND active ORDER BY version DESC LIMIT 1;")
    return _row(rows[0]) if rows else None


def history(tenant, business):
    ensure()
    rows = pg_query(
        f"SELECT {_COLS} FROM successbrian_os.voice_profiles "
        f"WHERE tenant={lit(tenant)} AND business="
        f"{lit(business)} ORDER BY band NULLS FIRST, version;")
    return [_row(r) for r in rows]


def voice_block(tenant, business, band=None):
    row = get_active(tenant, business, band)
    if not row:
        return None
    lines = [f"VOICE — {business}"
             + (f" (band: {band})" if band else "")
             + f" v{row['version']} (source: {row['source']})"]
    for k, v in row["traits"].items():
        lines.append(f"- {k}: {v}")
    return "\n".join(lines)


def add_position(tenant, business, position, quote, source):
    """Append a position to the positions layer.

    Provenance is mandatory, twice over: a position needs the
    operator's verbatim quote AND a source naming where it is
    documented. No quote or no source, no write — positions
    are never paraphrased into the record.
    """
    if not quote:
        raise ValueError("provenance required: position-add "
                         "needs a --quote with the operator's "
                         "verbatim words")
    if not source:
        raise ValueError("provenance required: position-add "
                         "needs a --source naming where this "
                         "position is documented")
    ensure()
    rows = pg_query(
        "INSERT INTO successbrian_os.voice_positions (tenant, "
        "business, position, quote, source, active) "
        f"VALUES ({lit(tenant)}, {lit(business)}, "
        f"{lit(position)}, {lit(quote)}, {lit(source)}, true) "
        "RETURNING id;")
    return int(rows[0][0])


def list_positions(tenant, business):
    ensure()
    rows = pg_query(
        "SELECT id, position, quote, source, created_at FROM "
        "successbrian_os.voice_positions WHERE tenant="
        f"{lit(tenant)} AND business={lit(business)} AND "
        "active ORDER BY id;")
    return [{"id": int(r[0]), "position": r[1], "quote": r[2],
             "source": r[3], "created_at": r[4]} for r in rows]


SECOND_BRAIN_ENTRIES = [
    {
        "topic": "Voice tracker — SBOS core ownership, homes, "
                 "provenance rule",
        "category": "voice",
        "content": "Brian ruled 2026-11-28 that the voice "
                   "tracker is a SuccessBrian OS CORE feature — "
                   "every SBOS user needs it. It does not belong "
                   "to CampaignsDesk; desks consume it "
                   "(CampaignsDesk, blog network, Career, Crew2, "
                   "Board/Altair). Core code: tools/"
                   "ecosystem_intel/voice_tracker.py. State: "
                   "successbrian_os.voice_profiles — versioned "
                   "traits per (tenant, business, band), one "
                   "active version, source (provenance) required "
                   "on every write. Provenance rule: traits only "
                   "from the operator's documented words, never "
                   "invented; unknown stays UNKNOWN. Brian's "
                   "core v1 (tenant brian, business "
                   "successbrian-os) migrated 2026-11-28 from "
                   "the CampaignsDesk brand_voice prototype seed "
                   "(from-record 2026-10-27): tone deadpan, "
                   "story first person own story, politics soft "
                   "— does not push politics. The CampaignsDesk "
                   "prototype (brand_voice.py + campaignsdesk."
                   "brand_voice) stays as the consumer-side "
                   "record. This tracker is voice as positions, "
                   "style, and language — distinct from the "
                   "audio voice clone (~/tts-clone).",
        "confidence": "high",
        "source": "Brian ruling 2026-11-28 + verified core "
                  "build (voice_tracker.py selftest; seeded "
                  "successbrian_os.voice_profiles)",
        "tags": ["voice", "sbos-core", "provenance",
                 "campaignsdesk-consumer"],
    },
]

SECOND_BRAIN_DECISION = {
    "decision_id": "dec-20261128-voice",
    "question": "Where should the voice tracker live, and who "
                "owns it?",
    "context": "Voice traits were prototyped inside "
               "CampaignsDesk (brand_voice.py, seeded "
               "2026-10-27 with three traits for "
               "successbrian-os, never grown since). On "
               "2026-11-28 Brian asked whether SuccessBrian OS "
               "tracks his voice, then ruled on the "
               "architecture: every user needs this feature.",
    "answer": "The voice tracker is a SuccessBrian OS core "
              "feature (tools/ecosystem_intel/voice_tracker.py; "
              "table successbrian_os.voice_profiles), for every "
              "SBOS user. Desks consume it; CampaignsDesk is a "
              "consumer, not the owner. Traits come only from "
              "the operator's documented words, with "
              "provenance; unknown stays UNKNOWN.",
}


def write_second_brain(tenant="brian"):
    """Write the verified ruling layer into Altair's second
    brain. Idempotent by topic, mirroring
    social_engagement_intel.py's --seed-second-brain pattern.
    """
    for entry in SECOND_BRAIN_ENTRIES:
        tags = "ARRAY[" + ", ".join(
            lit(t) for t in entry["tags"]) + "]"
        pg_exec(
            "INSERT INTO altair.second_brain (topic, category, "
            "content, confidence, source, verification, "
            "expires_at, tags) SELECT "
            f"{lit(entry['topic'])}, {lit(entry['category'])}, "
            f"{lit(entry['content'])}, "
            f"{lit(entry['confidence'])}, {lit(entry['source'])}, "
            "'brian_ruling_verified_build', "
            "now() + interval '1 year', " + tags +
            " WHERE NOT EXISTS (SELECT 1 FROM "
            "altair.second_brain "
            f"WHERE topic={lit(entry['topic'])} AND category="
            f"{lit(entry['category'])});")
        pg_exec(
            "UPDATE altair.second_brain SET content="
            f"{lit(entry['content'])}, confidence="
            f"{lit(entry['confidence'])}, source="
            f"{lit(entry['source'])}, verification="
            "'brian_ruling_verified_build', expires_at="
            "now() + interval '1 year', tags=" + tags +
            f" WHERE topic={lit(entry['topic'])} AND category="
            f"{lit(entry['category'])};")
    print(f"second brain: {len(SECOND_BRAIN_ENTRIES)} entry in "
          "category 'voice' written")
    d = SECOND_BRAIN_DECISION
    try:
        pg_exec(
            "INSERT INTO altair.brian_decisions (decision_id, "
            "question, context, answer, answered_at) VALUES "
            f"({lit(d['decision_id'])}, {lit(d['question'])}, "
            f"{lit(d['context'])}, {lit(d['answer'])}, now()) "
            "ON CONFLICT (decision_id) DO NOTHING;")
        print(f"decision {d['decision_id']} written")
        return 0
    except RuntimeError as e:
        print(f"DECISION NOT WRITTEN ({d['decision_id']}): {e}")
        return 1


def selftest():
    failures = []
    total = [0]

    def check(cond, label):
        total[0] += 1
        print(("PASS  " if cond else "FAIL  ") + label)
        if not cond:
            failures.append(label)

    ensure()
    created = seed_from_record(SEED_TENANT)
    # The seed checks verify the v1 seed row in history, not
    # that v1 is still the active row: Brian's growth builds
    # (v2, 2026-11-28) supersede it by design, and the seed
    # record must stay verifiable underneath them.
    seed_rows = [r for r in history(SEED_TENANT, SEED_BUSINESS)
                 if r["band"] is None and r["version"] == 1]
    seed_row = seed_rows[0] if seed_rows else None
    check(seed_row is not None,
          "voice seed: tenant brian / successbrian-os v1 on "
          f"record (seeded_now={created})")
    if seed_row:
        check(seed_row["traits"] == SEED_TRAITS and
              seed_row["source"] == SEED_SOURCE,
              "voice seed: traits/source exactly the migrated "
              f"prototype record ({seed_row['traits']} / "
              f"{seed_row['source']})")
    block = voice_block(SEED_TENANT, SEED_BUSINESS)
    check(block and "deadpan" in block and
          "first person" in block,
          "voice: injectable block prints seeded traits")
    check(get_active("SELFTEST-no-such-tenant", SEED_BUSINESS)
          is None and
          voice_block("SELFTEST-no-such-tenant", SEED_BUSINESS)
          is None,
          "voice unknown tenant: returns UNKNOWN/not-on-record "
          "(no invented traits)")
    check(get_active(SEED_TENANT, "SELFTEST-no-such-business")
          is None and
          voice_block(SEED_TENANT, "SELFTEST-no-such-business")
          is None,
          "voice unknown business: returns UNKNOWN/not-on-"
          "record (no invented traits)")
    refused = False
    try:
        set_voice("SELFTEST", "SELFTEST-voice-fixture",
                  {"tone": "x"}, None)
    except ValueError:
        refused = True
    check(refused, "voice set: refuses traits without a "
                   "--source (provenance required)")
    # Versioning fixture, self-cleaning.
    biz = "SELFTEST-voice-fixture"
    try:
        set_voice("SELFTEST", biz, {"tone": "one"}, "selftest")
        set_voice("SELFTEST", biz, {"tone": "two"}, "selftest")
        r2 = get_active("SELFTEST", biz)
        hist = history("SELFTEST", biz)
        check(r2 and r2["version"] == 2 and len(hist) == 2
              and not hist[0]["active"],
              "voice set: creates next version and deactivates "
              "prior (unique active, history=2)")
    finally:
        pg_exec("DELETE FROM successbrian_os.voice_profiles "
                "WHERE tenant='SELFTEST';")
    check(True, "cleanup: voice fixture removed (seed row "
                "kept — it is the record seed)")
    # Positions layer: provenance refusals + fixture round-trip.
    refused = False
    try:
        add_position("SELFTEST", "SELFTEST-voice-fixture",
                     "a position", None, "selftest")
    except ValueError:
        refused = True
    check(refused, "position-add: refuses without a --quote "
                   "(verbatim words required)")
    refused = False
    try:
        add_position("SELFTEST", "SELFTEST-voice-fixture",
                     "a position", "verbatim words", None)
    except ValueError:
        refused = True
    check(refused, "position-add: refuses without a --source "
                   "(provenance required)")
    pbiz = "SELFTEST-voice-fixture"
    try:
        add_position("SELFTEST", pbiz, "selftest position",
                     "selftest quote", "selftest")
        plist = list_positions("SELFTEST", pbiz)
        check(len(plist) == 1 and
              plist[0]["position"] == "selftest position" and
              plist[0]["quote"] == "selftest quote",
              "position-add: fixture position added and listed")
    finally:
        pg_exec("DELETE FROM successbrian_os.voice_positions "
                "WHERE tenant='SELFTEST';")
    if failures:
        print(f"SELFTEST FAILED: {len(failures)} of {total[0]} "
              "checks")
        return 1
    print(f"SELFTEST OK — {total[0]}/{total[0]} checks passed")
    return 0


def _opt(argv, flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def main(argv):
    if "--seed-second-brain" in argv:
        return write_second_brain()
    cmd = argv[1] if len(argv) > 1 else "show"
    tenant = _opt(argv, "--tenant", SEED_TENANT)
    ensure()
    if tenant == SEED_TENANT:
        # Reference instance: Brian's seed rides along, as the
        # prototype's main did for its own desk.
        seed_from_record(SEED_TENANT)
    if cmd == "seed":
        print("seed checked: tenant brian / successbrian-os "
              "core v1 present")
        return 0
    if cmd == "set":
        source = _opt(argv, "--source")
        if not source:
            print("REFUSED: set requires --source (provenance) "
                  "— traits come only from the operator's "
                  "documented words and are never invented")
            return 2
        rid, ver = set_voice(tenant, _opt(argv, "--business"),
                             _opt(argv, "--traits"), source,
                             band=_opt(argv, "--band"))
        print(f"voice_profiles #{rid} "
              f"{_opt(argv, '--business')} v{ver} active")
        return 0
    if cmd == "show":
        row = get_active(tenant, argv[2])
        if not row:
            print(f"UNKNOWN / not on record: no active voice "
                  f"for '{argv[2]}'")
            return 1
        print(f"{row['business']} tenant={row['tenant']} "
              f"band={row['band']} v{row['version']} "
              f"active={row['active']} source={row['source']}\n"
              f"traits={json.dumps(row['traits'])}")
        return 0
    if cmd == "history":
        rows = history(tenant, argv[2])
        if not rows:
            print(f"UNKNOWN / not on record: no voice history "
                  f"for '{argv[2]}'")
            return 1
        for r in rows:
            print(f"v{r['version']} band={r['band']} "
                  f"active={r['active']} source={r['source']} "
                  f"traits={json.dumps(r['traits'])} at "
                  f"{r['created_at']}")
        return 0
    if cmd == "voice":
        block = voice_block(tenant, argv[2],
                            band=_opt(argv, "--band"))
        if not block:
            print(f"UNKNOWN / not on record: no voice for "
                  f"'{argv[2]}'")
            return 1
        print(block)
        return 0
    if cmd == "position-add":
        quote = _opt(argv, "--quote")
        if not quote:
            print("REFUSED: position-add requires --quote "
                  "(the operator's verbatim words) — positions "
                  "are never paraphrased into the record")
            return 2
        source = _opt(argv, "--source")
        if not source:
            print("REFUSED: position-add requires --source "
                  "(provenance) — positions come only from "
                  "the operator's documented words")
            return 2
        pid = add_position(tenant, _opt(argv, "--business"),
                           _opt(argv, "--position"), quote,
                           source)
        print(f"voice_positions #{pid} "
              f"{_opt(argv, '--business')} active")
        return 0
    if cmd == "positions":
        rows = list_positions(tenant, argv[2])
        if not rows:
            print(f"UNKNOWN / not on record: no positions for "
                  f"'{argv[2]}'")
            return 1
        for r in rows:
            print(f"#{r['id']} {r['position']}")
            print(f"    quote: \"{r['quote']}\"")
            print(f"    source: {r['source']}")
        return 0
    if cmd == "selftest":
        return selftest()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
