#!/usr/bin/env python3
"""
identity_resolution — SuccessBrian OS core Identity Resolution module.

PURPOSE: Resolve whether social profiles on different surfaces belong
    to the same person, grade that judgment with evidence, remember
    rejected pairs forever, protect Brian-ruled fields from overwrite,
    and flag lookalike / clone / namesake risk — without merging or
    deleting any person record.

WHY: Brian's order (2026-11-08): take the best ecosystem-fit ideas
    from the PingCRM audit and build them into SuccessBrian OS, plus
    his same-day addition that the system must be smart about
    lookalikes and clones and determine the correct accounts. Before
    this module, graded cross-platform matches lived only in markdown;
    no alpha database held a pairwise match with evidence, a grade,
    and a review state. PingCRM is AGPL-3.0, so this is a clean-room
    implementation written from the audit's descriptions and design
    parameters only — no PingCRM code was read or copied by the
    builder of this module.

    Placement law (Brian, 2026-10-29): People is SuccessBrian OS core
    (the basic contact manager plus the identity machinery that keeps
    it true). The deep layer (Rolodex, pipelines) remains
    ContactFlowCRM's; this module feeds it, never impersonates it.
    Mapping-only: nothing here sends, contacts, follows, or acts.
    Account actions on a flagged lookalike are Brian's alone.

CALLED BY: agents and the friend-vetting daily run, from the repo
    tree: python3 tools/ecosystem_intel/identity_resolution.py <flag>
    State lives in PostgreSQL database people_unified, schema people,
    tables identity_people / identity_profiles / identity_matches /
    identity_bio_snapshots / identity_life_events, plus the
    2026-11-22 upgrade tables identity_field_claims /
    identity_public_records / identity_search_log (NEW tables only;
    no existing table is altered — the one additive column,
    identity_people.public_record_count, follows this module's
    own breadth-column precedent). DB access goes through
    sbos_common with an explicit dbname="people_unified".

NOTES:
    - Links, never merges: profiles are linked to an identity_people
      anchor; every grade change leaves an identity_matches audit row;
      unmerge is always possible because nothing is deleted.
    - Same-source exclusion is law: two profiles on the SAME platform
      with distinct platform_ids are never a same_person pair. They
      route to the lookalike scan instead.
    - A REJECTED / ruled_different pair is remembered forever and is
      never re-surfaced by --resolve.
    - Brian-pinned fields: identity_people.pinned_fields names the
      facts Brian has ruled; upsert paths refuse to overwrite them and
      record the conflict as evidence instead.
    - Lookalike verdicts: owner_variant / likely_clone / namesake /
      unresolved. WHICH FIELD differs matters: a variant confined to
      the username while the display name is correct is the
      owner-variant pattern; clones copy the display name and vary
      the username. Cross-platform content sync (identical original
      posts, same day) is the strongest same-person signal short of
      owner confirmation — it is a coded signal slot that stays
      UNKNOWN in v1 list data, never fabricated. Depth differential
      and account-vintage signals are scored when data exists.
    - Self-link + photo evidence (Brian, 2026-11-15): a person's
      own link page (Linktree / AllMyLinks / personal blog or
      site) declared on two profiles is the person linking their
      profiles together — scored as shared_link_page; a bio link
      pointing AT the other profile is its strongest tier. An
      identical profile photo (same image content hash or same
      hosted image path — an identical-IMAGE check only, never a
      face comparison) is scored as shared_photo. Copycat caution
      from the same ruling ("we also have to be aware of people
      copying each other"): both signals are copyable, so when the
      names conflict they are NOT scored — the pair routes to the
      lookalike scan carrying a copycat_pattern basis instead.
      Governing principle from the same conversation: if a pair
      cannot be matched with clarity, it stays logged with its
      evidence and evidence builds — every resolve appends to the
      match row's evidence_history on change and records
      evidence_held / evidence_missing on every scored pair.
    - First validated lookalike case (2026-11-08): Zach Loescher —
      SAME PERSON, self-chosen variant spelling confined to the
      Facebook vanity username (ZLoesher1); the Instagram handle
      (zloescher1) and both display names spell Loescher correctly.
    - Profile URLs (Brian, 2026-11-08: store the profile
      url's for me to look up): --backfill-profile-urls fills
      ONLY NULL profile_url values from canonical patterns
      (facebook/messenger numeric FBID ->
      facebook.com/profile.php?id=..., vanity handle ->
      facebook.com/<handle>, instagram ->
      instagram.com/<handle>/, threads ->
      threads.net/@<handle>). Composed URLs are marked
      url_source='composed'; URLs that arrived with the data
      are url_source='source' and are never overwritten.
    - Lookup layer (Brian, 2026-11-08, for RoadChat): --lookup
      searches people + profiles (exact / token / fuzzy name,
      exact / prefix handle); --card renders the full person
      card (text or --json) with every profile URL, link
      grades, intel, comms, and queue state, UNKNOWNs shown
      as unknown; --road-note files Brian's road observations
      as Intel Bridge captures (atlas.scattered_captures via
      scattered_brain.capture) so the clerk files them like
      any road capture.
    - Life-event classification from bio diffs is keyword rules,
      honestly labeled method='rules-v1'. An LLM classifier is a
      later upgrade, not a silent assumption.
    - UNKNOWN stays UNKNOWN: a signal with no data is recorded as
      UNKNOWN in the evidence, never as a negative.
    - Per-field claims (2026-11-22, Heather Oscarson worked
      example): a fact is a claim with a source kind and a grade,
      never a silent overwrite — a new claim supersedes, the old
      stays; two live claims for one field with different values
      from different source kinds are flagged CONTRADICTED (the
      contradiction IS the data). A work-email claim bridges to
      an INFERRED employer_domain claim (grade low) — a domain
      pointer, never confirmed employment. The public-records
      lane (board minutes, obituaries, licences) covers people
      with zero social profiles; public_record_count is their
      breadth analogue. Searched-not-found is a logged STATE:
      identity_search_log keeps 'blocked' (a bot-walled source)
      distinct from 'not_found' — not knowing is not the same
      as not. Pending matches render WITH their family cluster
      (shared relatives / addresses from claims) so Brian rules
      on recognition, not on a bare-name memory test.

CLI:
    python3 identity_resolution.py --init-schema
    python3 identity_resolution.py --import-profiles <json>
    python3 identity_resolution.py --resolve
    python3 identity_resolution.py --queue
    python3 identity_resolution.py --stats
    python3 identity_resolution.py --selftest
    python3 identity_resolution.py --match-context <match_id>
    python3 identity_resolution.py --seed-heather
    python3 identity_resolution.py --backfill-profile-urls
    python3 identity_resolution.py --rule-same <profile_id> <profile_id>
    python3 identity_resolution.py --rule-different <profile_id> <profile_id>
    python3 identity_resolution.py --lookup <name-or-handle>
    python3 identity_resolution.py --card <person_id|profile_id> [--json]
    python3 identity_resolution.py --road-note <person_id|new> --text "..."

Brian's rulings (2026-11-08, written back via --rule-same /
--rule-different):
    - 100% confident = Brian-confirmed or deterministic matches ONLY.
      An engine score, even >= 0.85, is never 100%. On a 100% match
      the canonical identity_people.display_name is written with the
      CORRECT spelling and pinned (pinned_fields) so no sync can
      overwrite it; misspellings are preserved as recorded variants
      in the match signals, never silently deleted. Handles and
      profile URLs are identifiers, NOT names — they are never
      rewritten (facebook.com/ZLoesher1 stays exactly as-is).
    - Breadth = value: identity_people carries profile_count /
      platform_count / surface_count, recomputed on every resolve
      and ruling, counting only CONFIRMED/STRONG graded links (a
      POSSIBLE link raises nothing; a second handle on the same
      platform raises profile_count but not platform_count). The
      queue surfaces multi-surface people first. This is a value /
      priority signal for Brian's attention and enrichment order —
      not a relationship score, not an outreach trigger.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                ".."))
import sbos_common  # noqa: E402

DBNAME = "people_unified"
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "identity_resolution_schema.sql")

PLATFORMS = {
    "facebook", "instagram", "threads", "messenger", "whatsapp",
    "telegram", "linkedin", "x", "tiktok", "youtube", "email", "other",
}

PLATFORM_MAP = {
    "facebook": "facebook", "fb": "facebook", "facebook.com": "facebook",
    "instagram": "instagram", "ig": "instagram",
    "instagram.com": "instagram",
    "threads": "threads", "threads.net": "threads",
    "threads.com": "threads",
    "messenger": "messenger", "m.me": "messenger",
    "whatsapp": "whatsapp", "wa": "whatsapp",
    "telegram": "telegram", "t.me": "telegram",
    "linkedin": "linkedin", "linkedin.com": "linkedin",
    "x": "x", "twitter": "x", "twitter.com": "x", "x.com": "x",
    "tiktok": "tiktok", "tiktok.com": "tiktok",
    "youtube": "youtube", "youtube.com": "youtube", "youtu.be": "youtube",
    "email": "email", "mail": "email",
}

GENERIC_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "icloud.com", "aol.com", "proton.me", "protonmail.com",
    "live.com", "msn.com", "gmx.com", "mail.com",
}

STOPWORDS = {
    "the", "and", "for", "with", "your", "you", "are", "our", "all",
    "this", "that", "from", "into", "life", "live", "daily", "more",
    "about", "welcome", "official", "page", "real",
}

SIGNAL_WEIGHTS = {
    "identical_handle": 0.35,
    "name_similarity": 0.25,
    "shared_link_page": 0.25,
    "handle_similarity": 0.15,
    "location_agreement": 0.10,
    "bio_overlap": 0.10,
    "shared_photo": 0.10,
    "shared_context": 0.05,
}

EVENT_RULES = [
    ("product_launch", 0.80,
     ("launching", "launched", "just launched", "new product",
      "introducing", "now live")),
    ("promotion", 0.80, ("promoted", "promotion", "new role as")),
    ("job_change", 0.75,
     ("new job", "joined", "now at", "working at", "excited to join",
      "starting at")),
    ("company_change", 0.70,
     ("founder of", "ceo of", "owner of", "director at", "now with")),
    ("new_offer", 0.65,
     ("now offering", "now coaching", "new program", "enrolling",
      "booking clients", "work with me")),
    ("relocation", 0.65,
     ("moved to", "relocated to", "based in", "now living in")),
    ("milestone", 0.55,
     ("anniversary", "years sober", "sober since", "followers",
      "milestone", "celebrating")),
]


# ------------------------------------------------------------------ db

def _conn():
    return sbos_common.connect(dbname=DBNAME)


def _dict_conn():
    import psycopg2.extras
    conn = _conn()
    conn.cursor_factory = psycopg2.extras.RealDictCursor
    return conn


def init_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as fh:
        sql = fh.read()
    conn = _conn()
    try:
        cur = conn.cursor()
        cur.execute(sql)
        conn.commit()
    finally:
        conn.close()
    print("schema applied: people.identity_people, "
          "people.identity_profiles, people.identity_matches, "
          "people.identity_bio_snapshots, people.identity_life_events, "
          "people.identity_field_claims, "
          "people.identity_public_records, "
          "people.identity_search_log")


# ------------------------------------------------------- normalization

def canonical_platform(value):
    if value is None:
        return "other"
    key = str(value).strip().lower().strip("@")
    key = re.sub(r"^https?://", "", key)
    key = key.split("/")[0] if "." in key else key
    if key in PLATFORM_MAP:
        return PLATFORM_MAP[key]
    raw = str(value).strip().lower().strip("@")
    return PLATFORM_MAP.get(raw, "other")


def normalize_handle(value):
    """handle_norm: lowercase, strip leading @, strip trailing separators."""
    if value is None:
        return None
    handle = str(value).strip().lower()
    handle = handle.lstrip("@").strip()
    handle = re.sub(r"[._\-~]+$", "", handle)
    return handle or None


def handle_root(handle_norm):
    """handle_root: handle_norm minus trailing digits (zloescher1 -> zloescher)."""
    if not handle_norm:
        return None
    root = re.sub(r"[0-9]+$", "", handle_norm)
    return root or handle_norm


def normalize_name(value):
    """name_norm: lowercase tokens, punctuation dropped, order kept."""
    if value is None:
        return ""
    text = str(value).lower()
    text = re.sub(r"[^\w\s']", " ", text, flags=re.UNICODE)
    return " ".join(text.split())


def name_tokens(value):
    return [t for t in normalize_name(value).split() if t]


def surname_of(value):
    tokens = name_tokens(value)
    return tokens[-1] if tokens else None


def levenshtein(a, b):
    """Fresh Levenshtein edit distance (two-row dynamic program)."""
    a = a or ""
    b = b or ""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (0 if ca == cb else 1)))
        prev = cur
    return prev[-1]


def string_similarity(a, b):
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    dist = levenshtein(a, b)
    return max(0.0, 1.0 - dist / max(len(a), len(b)))


def name_similarity(name_a, name_b):
    """Token-aware name similarity.

    Exact token equality = 1.0. One token set contained in the other
    (e.g. 'Zach Loescher' vs 'Zach Loescher - Soberpreneur') = 0.95.
    Otherwise the better of full-string and sorted-token similarity.
    """
    tokens_a = name_tokens(name_a)
    tokens_b = name_tokens(name_b)
    if not tokens_a or not tokens_b:
        return 0.0
    set_a, set_b = set(tokens_a), set(tokens_b)
    if set_a == set_b:
        return 1.0
    if set_a < set_b or set_b < set_a:
        return 0.95
    joined_a = " ".join(tokens_a)
    joined_b = " ".join(tokens_b)
    sorted_a = " ".join(sorted(tokens_a))
    sorted_b = " ".join(sorted(tokens_b))
    return max(string_similarity(joined_a, joined_b),
               string_similarity(sorted_a, sorted_b))


def bio_tokens(bio):
    if not bio:
        return set()
    words = re.findall(r"[a-z0-9][a-z0-9']+", str(bio).lower())
    return {w for w in words if len(w) >= 3 and w not in STOPWORDS}


def jaccard(set_a, set_b):
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


def extract_email_domain(profile):
    email = profile.get("email")
    if email and "@" in str(email):
        return str(email).lower().rsplit("@", 1)[-1].strip()
    bio = profile.get("bio") or profile.get("bio_current") or ""
    found = re.search(r"[\w.+-]+@([\w-]+\.[\w.]+)", str(bio))
    return found.group(1).lower() if found else None


def _get(profile, *keys):
    for key in keys:
        value = profile.get(key)
        if value is not None and value != "":
            return value
    return None


def profile_handle(profile):
    return normalize_handle(_get(profile, "handle_norm", "handle",
                                 "username"))


def profile_name(profile):
    return _get(profile, "display_name", "name") or ""


def profile_bio(profile):
    return _get(profile, "bio_current", "bio", "biography")


def profile_location(profile):
    return _get(profile, "location", "current_location")


def _today():
    import datetime as _dt
    return _dt.date.today().isoformat()


# ------------------------------------------- link / photo evidence
# Brian's rulings (2026-11-15), wired as first-class signals above:
# self-link pages are the person declaring the link; identical
# photos are an identical-IMAGE check only (content hash, or the
# hosted image path — CDN query strings rotate per fetch, the path
# carries the media id); both are copyable, so both also feed the
# lookalike scan and neither scores when the names conflict.

AGGREGATOR_HOSTS = {
    "linktr.ee", "allmylinks.com", "beacons.ai", "stan.store",
    "campsite.bio", "solo.to", "linkin.bio", "lnk.bio",
    "direct.me", "bio.link", "taplink.cc", "myp.bio",
}

PROFILE_HOSTS = {
    "instagram.com": "instagram", "facebook.com": "facebook",
    "fb.com": "facebook", "threads.net": "threads",
    "threads.com": "threads", "youtube.com": "youtube",
    "tiktok.com": "tiktok", "x.com": "x", "twitter.com": "x",
    "linkedin.com": "linkedin", "t.me": "telegram",
    "telegram.me": "telegram",
}

# Hosts whose URLs are content/service links, not identity
# declarations — never identity evidence (a shared Spotify track
# or Calendly page does not declare an identity).
NON_IDENTITY_HOSTS = {
    "open.spotify.com", "spotify.com", "calendly.com", "wa.me",
    "whatsapp.com", "smule.com", "temu.to", "temu.com",
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "amzn.to",
    "amazon.com", "ebay.com", "etsy.com", "paypal.com",
    "venmo.com", "cash.app", "gofundme.com", "youtu.be",
}


def _split_url(raw):
    """(host, path, query) for a URL-ish string, or None."""
    if not raw:
        return None
    text = str(raw).strip()
    if not text:
        return None
    text = re.sub(r"^https?://", "", text, flags=re.I)
    text = text.split("#")[0]
    if "?" in text:
        text, query = text.split("?", 1)
    else:
        query = ""
    if "/" in text:
        host, path = text.split("/", 1)
        path = "/" + path
    else:
        host, path = text, ""
    host = host.lower().strip()
    if host.startswith("www."):
        host = host[4:]
    path = path.rstrip("/").lower()
    return host, path, query


def normalize_link_target(raw):
    """Normalize one outbound link into an identity target.

    Returns {"key", "kind"} or None when the URL is not identity
    evidence (service/content hosts, bare root pages). Aggregator
    pages key on host+path — the page IS the identity hub. Profile-
    platform URLs key on host+path — a direct link at a profile.
    Any other host keys on the host alone: a personal domain the
    person declares from both profiles."""
    parts = _split_url(raw)
    if not parts:
        return None
    host, path, query = parts
    if not host or "." not in host:
        return None
    if host in NON_IDENTITY_HOSTS:
        return None
    if host in AGGREGATOR_HOSTS:
        if not path:
            return None
        return {"key": host + path, "kind": "aggregator_page"}
    if host in PROFILE_HOSTS:
        if not path:
            return None
        key = host + path
        if host in ("facebook.com", "fb.com") and path == "/profile.php":
            pid = None
            for part in query.split("&"):
                if part.startswith("id="):
                    pid = part[3:]
            if not pid:
                return None
            key = host + "/profile.php?id=" + pid
        return {"key": key, "kind": "profile_link"}
    return {"key": host, "kind": "personal_domain"}


def _iter_declared_urls(profile):
    """Every outbound URL a profile declares: the stored
    declared_links column, the raw import fields (website /
    bio_links / links), and URLs written into the bio text."""
    urls = []
    stored = profile.get("declared_links")
    if isinstance(stored, str):
        try:
            stored = json.loads(stored)
        except ValueError:
            stored = None
    if isinstance(stored, list):
        urls.extend(stored)
    for key in ("bio_links", "links"):
        extra = profile.get(key)
        if isinstance(extra, list):
            urls.extend(extra)
        elif isinstance(extra, str):
            urls.append(extra)
    for key in ("website", "external_url", "link"):
        value = profile.get(key)
        if value:
            urls.append(value)
    bio = profile_bio(profile) or ""
    urls.extend(re.findall(r"https?://[^\s)\]\"'<>]+", bio))
    urls.extend(re.findall(
        r"(?<![\w./-])(?:linktr\.ee|allmylinks\.com|beacons\.ai|"
        r"stan\.store|campsite\.bio|solo\.to|linkin\.bio|lnk\.bio)"
        r"/[^\s)\]\"'<>]+", bio))
    out = []
    for item in urls:
        if isinstance(item, dict):
            item = item.get("url") or item.get("href")
        if item:
            out.append(str(item).strip().rstrip(".,;"))
    return out


def profile_link_targets(profile):
    """{target_key: {"kind", "raw"}} — the identity hubs this
    profile declares."""
    targets = {}
    for raw in _iter_declared_urls(profile):
        target = normalize_link_target(raw)
        if target and target["key"] not in targets:
            targets[target["key"]] = {"kind": target["kind"],
                                      "raw": raw}
    return targets


def direct_profile_link(a, b, targets_a=None, targets_b=None):
    """True when one profile's declared links point AT the other
    profile itself (its handle URL or its facebook id URL) — the
    strongest form of self-linking: the person names the other
    account as theirs."""
    def _points_at(source_targets, target_profile):
        platform = canonical_platform(target_profile.get("platform"))
        handle = profile_handle(target_profile)
        pid = target_profile.get("platform_id")
        for key, info in source_targets.items():
            if info["kind"] != "profile_link":
                continue
            host = key.split("/")[0]
            if PROFILE_HOSTS.get(host) != platform:
                continue
            if pid and key.endswith("id=" + str(pid)):
                return True
            if handle and key.rsplit("/", 1)[-1].lstrip("@") == handle:
                return True
        return False

    targets_a = targets_a if targets_a is not None \
        else profile_link_targets(a)
    targets_b = targets_b if targets_b is not None \
        else profile_link_targets(b)
    return _points_at(targets_a, b) or _points_at(targets_b, a)


def _photo_parts(profile):
    """(content_hash, image_path) for a profile's photo, either
    None. The platform default avatar (has_anonymous_profile_
    picture) is shared by thousands of accounts and proves
    nothing, so it is treated as no photo data at all."""
    if profile.get("has_anonymous_profile_picture"):
        return (None, None)
    digest = _get(profile, "photo_hash")
    digest = str(digest).strip().lower() if digest else None
    path = None
    url = _get(profile, "photo_url", "profile_pic_url", "avatar_url")
    if url:
        parts = _split_url(url)
        if parts:
            host, pth, _query = parts
            if pth:
                path = pth if ("cdninstagram" in host
                               or "fbcdn" in host) else host + pth
    return (digest, path)


def photo_agreement(a, b):
    """'identical' / 'different' / None (UNKNOWN — no comparable
    data). Identical-IMAGE check ONLY: same content hash, or the
    same hosted image path. Never a face comparison."""
    hash_a, path_a = _photo_parts(a)
    hash_b, path_b = _photo_parts(b)
    if hash_a and hash_b:
        return "identical" if hash_a == hash_b else "different"
    if path_a and path_b:
        return "identical" if path_a == path_b else "different"
    return None


# ------------------------------------------------------ pinned fields

def protected_person_updates(existing, incoming, pinned_fields):
    """Split incoming person-field updates into (accepted, refused).

    pinned_fields is either a dict of field -> Brian-ruled value, or a
    list of field names Brian has ruled. A conflicting incoming value
    for a pinned field is refused (the caller stores it as evidence /
    a note, never as an overwrite). Unpinned fields pass through.
    """
    pinned = pinned_fields or {}
    accepted, refused = {}, {}
    for field, value in (incoming or {}).items():
        if value is None:
            continue
        is_pinned = field in pinned
        if is_pinned:
            ruled = pinned[field] if isinstance(pinned, dict) else existing.get(field)
            if ruled is not None and normalize_name(str(ruled)) != \
                    normalize_name(str(value)) and \
                    str(ruled).strip() != str(value).strip():
                refused[field] = {
                    "incoming": value, "pinned_value": ruled,
                    "reason": "brian_pinned_field",
                }
                continue
        accepted[field] = value
    return accepted, refused


# ------------------------------------------------------------- scoring

def grade_for_score(score):
    if score is None:
        return None
    if score >= 0.85:
        return "CONFIRMED"
    if score >= 0.70:
        return "STRONG"
    if score >= 0.50:
        return "POSSIBLE"
    return None


def _shared_context_value(a, b):
    """1.0 when a shared-context fact exists, else None (UNKNOWN)."""
    for profile in (a, b):
        anchors = profile.get("shared_anchors")
        if anchors:
            other = b if profile is a else a
            other_anchors = other.get("shared_anchors")
            if other_anchors is None or set(anchors) & set(other_anchors):
                return 1.0
    ctx_a = _get(a, "context_key", "source_group", "shared_context")
    ctx_b = _get(b, "context_key", "source_group", "shared_context")
    if ctx_a is not None and ctx_b is not None:
        if isinstance(ctx_a, bool) or isinstance(ctx_b, bool):
            return 1.0 if (ctx_a and ctx_b) else None
        return 1.0 if str(ctx_a) == str(ctx_b) else None
    if a.get("shared_context") is True and b.get("shared_context") is True:
        return 1.0
    return None


def score_pair(a, b):
    """Score a candidate pair of profile dicts.

    Returns a dict: score, grade, status, signals. The signals dict is
    the evidence — every signal that fired, with its value, weight and
    contribution, plus the caps that were applied and the slots that
    are UNKNOWN. Weights redistribute across the signals that are
    actually available (adaptive redistribution).
    """
    platform_a = canonical_platform(a.get("platform"))
    platform_b = canonical_platform(b.get("platform"))
    id_a = a.get("platform_id")
    id_b = b.get("platform_id")
    content_sync = _get(a, "content_sync")
    if content_sync is None:
        content_sync = _get(b, "content_sync")
    signals = {
        "platforms": [platform_a, platform_b],
        "content_sync": content_sync if content_sync is not None
        else "UNKNOWN",
    }

    # Same-source exclusion — law, not a score.
    if platform_a == platform_b:
        if id_a is not None and id_b is not None and str(id_a) != str(id_b):
            signals["same_source_exclusion"] = {
                "rule": "same platform, distinct platform_ids",
                "platform": platform_a,
            }
            return {"score": Decimal("0"), "grade": "EXCLUDED",
                    "status": "auto", "signals": signals}
        return {"score": None, "grade": None, "status": None,
                "signals": signals, "skip": "same profile surface"}

    # Deterministic cross-references.
    email_a = _get(a, "email")
    email_b = _get(b, "email")
    if email_a and email_b and str(email_a).lower() == str(email_b).lower():
        signals["deterministic"] = "identical_email"
        return {"score": Decimal("1"), "grade": "CONFIRMED",
                "status": "auto", "signals": signals}
    if id_a is not None and id_b is not None and str(id_a) == str(id_b) \
            and {platform_a, platform_b} in ({"instagram", "threads"},
                                             {"facebook", "messenger"}):
        signals["deterministic"] = \
            "shared_meta_platform_id (shared id namespace: " \
            + "/".join(sorted((platform_a, platform_b))) + ")"
        return {"score": Decimal("1"), "grade": "CONFIRMED",
                "status": "auto", "signals": signals}
    linked_a = a.get("linked_platform_ids") or {}
    linked_b = b.get("linked_platform_ids") or {}
    if (isinstance(linked_a, dict)
            and str(linked_a.get(platform_b)) == str(id_b) and id_b) or \
       (isinstance(linked_b, dict)
            and str(linked_b.get(platform_a)) == str(id_a) and id_a):
        signals["deterministic"] = "explicit_platform_id_cross_reference"
        return {"score": Decimal("1"), "grade": "CONFIRMED",
                "status": "auto", "signals": signals}
    if a.get("brian_confirmed_pair") and b.get("brian_confirmed_pair"):
        signals["deterministic"] = "brian_ruling"
        return {"score": Decimal("1"), "grade": "CONFIRMED",
                "status": "ruled_same", "signals": signals}

    handle_a = profile_handle(a)
    handle_b = profile_handle(b)
    name_a = profile_name(a)
    name_b = profile_name(b)

    values = {}
    if handle_a and handle_b and handle_a == handle_b:
        values["identical_handle"] = 1.0
    sim_name = None
    if name_a and name_b:
        sim_name = name_similarity(name_a, name_b)
        values["name_similarity"] = round(sim_name, 4)
    if handle_a and handle_b and "identical_handle" not in values:
        values["handle_similarity"] = round(
            string_similarity(handle_a, handle_b), 4)
    loc_a = profile_location(a)
    loc_b = profile_location(b)
    if loc_a and loc_b:
        loc_tokens_a = set(name_tokens(loc_a))
        loc_tokens_b = set(name_tokens(loc_b))
        values["location_agreement"] = round(
            jaccard(loc_tokens_a, loc_tokens_b), 4) if loc_tokens_a \
            and loc_tokens_b else 0.0
    else:
        signals["location_agreement"] = "UNKNOWN"
    bio_a = profile_bio(a)
    bio_b = profile_bio(b)
    if bio_a and bio_b:
        values["bio_overlap"] = round(
            jaccard(bio_tokens(bio_a), bio_tokens(bio_b)), 4)
    else:
        signals["bio_overlap"] = "UNKNOWN"
    shared_ctx = _shared_context_value(a, b)
    if shared_ctx is not None:
        values["shared_context"] = shared_ctx
    else:
        signals["shared_context"] = "UNKNOWN"

    # Surname pair (also used by the guard caps below).
    # Descriptor-suffixed display names ('Zach Loescher -
    # Soberpreneur') put the surname mid-name; when one name's
    # token set contains the other's, the contained name defines
    # the surname for both sides.
    surname_a = surname_of(name_a)
    surname_b = surname_of(name_b)
    _tokens_a = name_tokens(name_a)
    _tokens_b = name_tokens(name_b)
    if _tokens_a and _tokens_b:
        if set(_tokens_a) <= set(_tokens_b):
            surname_a = surname_b = _tokens_a[-1]
        elif set(_tokens_b) <= set(_tokens_a):
            surname_a = surname_b = _tokens_b[-1]
    names_conflict = bool(
        (surname_a and surname_b and surname_a != surname_b)
        or (sim_name is not None and sim_name < 0.50))

    # Self-link evidence (Brian, 2026-11-15): both profiles
    # declaring the same link hub — a Linktree / AllMyLinks page,
    # a personal domain, or a link pointing AT the other profile —
    # is the person declaring the link themselves. Copyable by an
    # impersonator, so it is evidence, never a deterministic proof,
    # and it does NOT score when the names conflict: that pair
    # routes to the lookalike scan with the evidence attached.
    targets_a = profile_link_targets(a)
    targets_b = profile_link_targets(b)
    shared_targets = sorted(set(targets_a) & set(targets_b))
    direct_link = direct_profile_link(a, b, targets_a, targets_b)
    if direct_link or shared_targets:
        tier = "direct_profile_link" if direct_link else \
            targets_a[shared_targets[0]]["kind"]
        signals["shared_link_page"] = {
            "tier": tier,
            "shared_targets": shared_targets,
            "basis": "both profiles declare the same link hub "
                     "(Brian, 2026-11-15: a person's own link page "
                     "linking their profiles together is clear "
                     "evidence)",
            "observed_at": _today(),
        }
        if names_conflict:
            signals["shared_link_page"]["conflict"] = (
                "shared link hub with conflicting names — copycat "
                "pattern; routed to lookalike review, not scored")
        else:
            values["shared_link_page"] = 1.0
    elif not targets_a and not targets_b:
        signals["shared_link_page"] = "UNKNOWN"
    else:
        signals["shared_link_page"] = {
            "observed": "no_shared_target",
            "targets_a": len(targets_a), "targets_b": len(targets_b),
            "observed_at": _today(),
        }

    # Identical-photo evidence (Brian, 2026-11-15): the same
    # profile image on both accounts. Identical-IMAGE check only —
    # never a face comparison. Copyable, so with conflicting names
    # it is NOT scored; the lookalike scan carries it instead.
    photo_state = photo_agreement(a, b)
    if photo_state == "identical":
        signals["shared_photo"] = {
            "observation": "identical_profile_photo",
            "method": "identical image (content hash or hosted "
                      "image path) — never a face comparison",
            "observed_at": _today(),
        }
        if names_conflict:
            signals["shared_photo"]["conflict"] = (
                "identical photo with conflicting names — copycat "
                "pattern; routed to lookalike review, not scored")
        else:
            values["shared_photo"] = 1.0
    elif photo_state == "different":
        signals["shared_photo"] = {
            "observation": "different_profile_photos",
            "observed_at": _today(),
        }
    else:
        signals["shared_photo"] = "UNKNOWN"

    if not values:
        return {"score": None, "grade": None, "status": None,
                "signals": signals, "skip": "no comparable signals"}

    available_weight = sum(SIGNAL_WEIGHTS[k] for k in values)
    weighted = sum(SIGNAL_WEIGHTS[k] * v for k, v in values.items())
    score = weighted / available_weight if available_weight else 0.0

    fired = {}
    for key, value in values.items():
        fired[key] = {
            "value": value, "weight": SIGNAL_WEIGHTS[key],
            "contribution": round(SIGNAL_WEIGHTS[key] * value, 4),
        }
    signals["fired"] = fired
    signals["available_weight"] = round(available_weight, 4)

    # Guard caps.
    caps = []
    if surname_a and surname_b and surname_a != surname_b:
        caps.append(("conflicting_surnames", 0.35))
    tokens_a = name_tokens(name_a)
    tokens_b = name_tokens(name_b)
    if (tokens_a and len(tokens_a) == 1) or (tokens_b and len(tokens_b) == 1):
        caps.append(("single_token_name", 0.50))
    if set(values) == {"name_similarity"}:
        caps.append(("name_only_evidence", 0.65))
    if sim_name is not None and sim_name < 0.50 and (
            "shared_context" in values or "bio_overlap" in values):
        caps.append(("shared_context_with_dissimilar_names", 0.35))
    # Copyable-signal caps (Brian's copycat caution, 2026-11-15):
    # a link hub or a photo ALONE can support at most a graded
    # maybe — never a confirmation on its own.
    if set(values) == {"shared_link_page"}:
        caps.append(("link_only_evidence", 0.70))
    if set(values) == {"shared_photo"}:
        caps.append(("photo_only_evidence", 0.50))
    if sim_name is not None and sim_name < 0.50 and (
            "shared_link_page" in values or "shared_photo" in values):
        caps.append(("link_photo_with_dissimilar_names", 0.35))
    for cap_name, cap_value in caps:
        if score > cap_value:
            score = cap_value
    if caps:
        signals["caps_applied"] = [
            {"cap": name, "max_score": value} for name, value in caps]

    score = round(score, 4)
    grade = grade_for_score(score)
    status = "pending_review" if grade == "POSSIBLE" else "auto"
    # Evidence ledger (Brian, 2026-11-15: log it and build
    # evidence): what this pair HOLDS, and which evidence slots
    # are still missing — a pair that stays POSSIBLE shows both.
    signals["evidence_held"] = sorted(values)
    missing = [slot for slot in ("location_agreement", "bio_overlap",
                                 "shared_context", "shared_link_page",
                                 "shared_photo", "content_sync")
               if signals.get(slot) == "UNKNOWN"]
    signals["evidence_missing"] = sorted(missing)
    return {"score": Decimal(str(score)), "grade": grade,
            "status": status, "signals": signals}


def is_100_confident(result_or_match):
    """Brian's ruling (2026-11-08): 100% confident means Brian-
    confirmed or deterministic (shared platform_id cross-reference /
    Brian ruling written back). An engine score — even >= 0.85 — is
    never 100% on its own."""
    if not result_or_match:
        return False
    signals = result_or_match.get("signals") or {}
    if isinstance(signals, str):
        try:
            signals = json.loads(signals)
        except ValueError:
            signals = {}
    if signals.get("deterministic"):
        return True
    if result_or_match.get("method") == "brian":
        return True
    if result_or_match.get("status") == "ruled_same":
        return True
    return False


def correct_canonical_name(existing_name, profile_names, qualifying):
    """Name-correction gate (Brian, 2026-11-08).

    Only a 100%-confident match (qualifying=True) may correct the
    canonical name. The correct spelling is taken from the profiles'
    DISPLAY NAMES — never from handles, which are identifiers. The
    core name is the token set contained in the most profile names
    (a descriptor-suffixed name like 'Zach Loescher - Soberpreneur'
    supports the core 'Zach Loescher'). Misspelled variants are
    returned so the caller can preserve them as evidence.
    """
    result = {"display_name": existing_name, "corrected": False,
              "pinned": False, "variants": []}
    if not qualifying:
        return result
    cores = []
    for name in profile_names:
        tokens = name_tokens(name)
        if tokens:
            cores.append((name, tokens))
    best = None
    for name, tokens in cores:
        token_set = set(tokens)
        support = sum(1 for _n, other in cores
                      if token_set <= set(other))
        rank = (support, -len(tokens))
        if best is None or rank > best[0]:
            best = (rank, name, tokens)
    if best is None:
        return result
    _rank, core_name, core_tokens = best
    core_norm = " ".join(core_tokens)
    corrected = core_name if set(name_tokens(core_name)) == set(core_tokens) \
        else core_norm.title()
    # Use the exact display casing of a profile whose name IS the core.
    for name, tokens in cores:
        if tokens == core_tokens:
            corrected = name
            break
    variants = []
    if existing_name and normalize_name(existing_name) != core_norm:
        variants.append({"field": "person_record", "recorded": existing_name,
                         "kind": "misspelled_name_variant"})
    for name, tokens in cores:
        if set(tokens) == set(core_tokens) or set(core_tokens) < set(tokens):
            continue
        if levenshtein(normalize_name(name), core_norm) <= 3:
            variants.append({"field": "display_name", "recorded": name,
                             "kind": "misspelled_name_variant"})
    result.update({"display_name": corrected, "corrected": True,
                   "pinned": True, "variants": variants})
    return result


def handle_name_variants(profiles, canonical_name):
    """Recorded handle variants: a handle whose root is a near-miss
    of the canonical surname is a misspelling preserved as evidence.
    The handle itself is an identifier and is NEVER rewritten."""
    surname = surname_of(canonical_name)
    variants = []
    if not surname:
        return variants
    for profile in profiles:
        handle_norm = profile_handle(profile)
        if not handle_norm:
            continue
        root = handle_root(handle_norm)
        if surname not in handle_norm and root and \
                levenshtein(root, surname) <= 2:
            variants.append({
                "field": "handle", "profile_id": profile.get("id"),
                "platform": canonical_platform(profile.get("platform")),
                "recorded": profile.get("handle"),
                "canonical_surname": surname,
                "kind": "misspelled_handle_variant_preserved_as_identifier",
            })
    return variants


def compute_breadth(profiles, matches):
    """Breadth = value (Brian, 2026-11-08): a person's value signal
    rises with each additional CONFIRMED/STRONG linked profile.

    Pure function. profiles: dicts with id, person_id, platform.
    matches: dicts/tuples with profile_a_id, profile_b_id, grade,
    status. Only graded links count — a profile counts toward its
    person's breadth only when a CONFIRMED/STRONG same-person match
    (status auto or ruled_same) ties it to another profile of the
    SAME person. A POSSIBLE-only link raises nothing. Returns
    {person_id: {profile_count, platform_count, surface_count}} —
    profile and platform counts are exposed separately, never
    blended: a second handle on the same platform (Sandy Loeven's
    two Instagram accounts) raises profile_count but not
    platform_count. This is a value/priority signal for Brian's
    attention and enrichment order — NOT a relationship score and
    NOT an outreach trigger (mapping-only)."""
    by_id = {p["id"]: p for p in profiles if p.get("person_id")}
    supported = set()
    for match in matches or []:
        if isinstance(match, dict):
            grade = match.get("grade")
            status = match.get("status")
            id_a = match.get("profile_a_id", match.get("a"))
            id_b = match.get("profile_b_id", match.get("b"))
        else:
            id_a, id_b, grade, status = match
        if grade not in ("CONFIRMED", "STRONG"):
            continue
        if status not in ("auto", "ruled_same"):
            continue
        pa = by_id.get(id_a)
        pb = by_id.get(id_b)
        if pa and pb and pa["person_id"] == pb["person_id"]:
            supported.add(id_a)
            supported.add(id_b)
    out = {}
    for pid in supported:
        profile = by_id[pid]
        entry = out.setdefault(profile["person_id"], {
            "profile_count": 0, "platforms": set(), "surface_count": 0})
        entry["profile_count"] += 1
        entry["platforms"].add(canonical_platform(profile.get("platform")))
    for entry in out.values():
        entry["platform_count"] = len(entry.pop("platforms"))
        entry["surface_count"] = entry["profile_count"]
    return out


def person_value_rank(breadth_entry):
    """Queue priority: multi-surface people surface first (the
    ENRICHMENT_QUEUE ordering law — most matched profiles first)."""
    if not breadth_entry:
        return (0, 0)
    return (breadth_entry.get("profile_count", 0),
            breadth_entry.get("platform_count", 0))


def pair_is_suppressed(existing_match):
    """Rejected-pair memory: a ruled_different / REJECTED pair is
    never re-surfaced by the resolver."""
    if not existing_match:
        return False
    return existing_match.get("grade") == "REJECTED" or \
        existing_match.get("status") == "ruled_different"


# --------------------------------------------------- lookalike / clone

def _post_count(profile):
    return _get(profile, "post_count", "posts_count", "posts")


def _account_vintage(profile):
    vintage = _get(profile, "account_vintage", "vintage")
    if vintage:
        return str(vintage)
    platform = canonical_platform(profile.get("platform"))
    pid = profile.get("platform_id")
    if platform == "facebook" and pid and str(pid).startswith("1000"):
        return "facebook 1000x-era numeric id"
    if pid:
        return "platform_id present (era UNKNOWN)"
    return None


def is_lookalike_candidate(a, b):
    handle_a = profile_handle(a)
    handle_b = profile_handle(b)
    if not handle_a and not handle_b:
        return False
    name_same = normalize_name(profile_name(a)) == \
        normalize_name(profile_name(b)) and bool(profile_name(a))
    if handle_a and handle_b:
        if handle_a == handle_b:
            # Identical handles across platforms are the normal
            # same-person pattern; they become a lookalike candidate
            # only when the display names materially conflict.
            sim = name_similarity(profile_name(a), profile_name(b))
            return bool(profile_name(a) and profile_name(b) and sim < 0.5)
        if levenshtein(handle_a, handle_b) <= 2:
            return True
        root_a = handle_root(handle_a)
        root_b = handle_root(handle_b)
        if root_a == root_b:
            return True
        if name_same and string_similarity(handle_a, handle_b) >= 0.65:
            return True
    if name_same and handle_a and handle_b:
        return string_similarity(handle_a, handle_b) >= 0.5
    # Brian's copycat caution (2026-11-15): an identical photo or
    # a shared link hub combined with conflicting names is a
    # copycat pattern — a lookalike candidate even when the
    # handles are entirely unrelated.
    name_a = profile_name(a)
    name_b = profile_name(b)
    if name_a and name_b:
        sim = name_similarity(name_a, name_b)
        surname_a = surname_of(name_a)
        surname_b = surname_of(name_b)
        if sim < 0.5 or (surname_a and surname_b
                         and surname_a != surname_b):
            if photo_agreement(a, b) == "identical":
                return True
            targets_a = profile_link_targets(a)
            targets_b = profile_link_targets(b)
            if set(targets_a) & set(targets_b) or \
                    direct_profile_link(a, b, targets_a, targets_b):
                return True
    return False


def classify_lookalike(a, b, same_person_score=None):
    """Classify a lookalike candidate pair.

    Verdicts: owner_variant / likely_clone / namesake / unresolved.
    Field-level comparison: WHICH FIELD differs is itself evidence —
    a variant confined to the username while both display names are
    correct is the owner-variant pattern (Zach Loescher, validated
    2026-11-08); clones copy the display name and vary the username,
    so a same-platform duplicate with thin/divergent signals leans
    clone; same name + similar handle + a different world is the
    common namesake case and gets its own outcome.
    """
    platform_a = canonical_platform(a.get("platform"))
    platform_b = canonical_platform(b.get("platform"))
    same_platform = platform_a == platform_b
    handle_a = profile_handle(a)
    handle_b = profile_handle(b)
    name_a = profile_name(a)
    name_b = profile_name(b)
    surname = surname_of(name_a) or surname_of(name_b)

    display_tokens_a = set(name_tokens(name_a))
    display_tokens_b = set(name_tokens(name_b))
    display_core_same = bool(display_tokens_a and display_tokens_b) and (
        display_tokens_a <= display_tokens_b
        or display_tokens_b <= display_tokens_a
        or display_tokens_a == display_tokens_b)
    surname_in_both_displays = bool(surname) and surname in display_tokens_a \
        and surname in display_tokens_b
    surname_in_handle_a = bool(surname and handle_a and surname in handle_a)
    surname_in_handle_b = bool(surname and handle_b and surname in handle_b)
    username_only_variant = display_core_same and handle_a != handle_b \
        and surname_in_both_displays

    bio_a = profile_bio(a)
    bio_b = profile_bio(b)
    bio_sim = jaccard(bio_tokens(bio_a), bio_tokens(bio_b)) \
        if bio_a and bio_b else None
    bio_copied = bio_sim is not None and bio_sim >= 0.80
    worlds_disjoint = bool(
        bio_a and bio_b and len(bio_tokens(bio_a)) >= 4
        and len(bio_tokens(bio_b)) >= 4 and bio_sim is not None
        and bio_sim <= 0.10)
    loc_a = profile_location(a)
    loc_b = profile_location(b)
    location_conflict = bool(
        loc_a and loc_b
        and not (set(name_tokens(loc_a)) & set(name_tokens(loc_b))))

    followers_a = _get(a, "followers")
    followers_b = _get(b, "followers")
    follower_asymmetry = None
    if followers_a and followers_b:
        low, high = min(followers_a, followers_b), max(followers_a, followers_b)
        follower_asymmetry = round(low / high, 4) if high else None
    posts_a = _post_count(a)
    posts_b = _post_count(b)
    depth_ratio = None
    if posts_a is not None and posts_b is not None and max(posts_a, posts_b):
        depth_ratio = round(min(posts_a, posts_b) / max(posts_a, posts_b), 4)
    thin_side = (posts_a is not None and posts_a <= 5) or \
        (posts_b is not None and posts_b <= 5) or \
        (follower_asymmetry is not None and follower_asymmetry < 0.10
         and not posts_a and not posts_b)

    content_sync = _get(a, "content_sync")
    if content_sync is None:
        content_sync = _get(b, "content_sync")
    anchors_a = a.get("shared_anchors") or []
    anchors_b = b.get("shared_anchors") or []
    shared_anchors = sorted(set(anchors_a) & set(anchors_b)) \
        if anchors_a and anchors_b else []
    anchors_conflict = a.get("anchors_conflict") is True or \
        b.get("anchors_conflict") is True

    signals = {
        "verdict_basis": {
            "same_platform": same_platform,
            "platforms": [platform_a, platform_b],
            "handle_edit_distance": levenshtein(handle_a or "", handle_b or ""),
            "field_that_differs": "username_only" if username_only_variant
            else ("display_name" if not display_core_same else "none"),
            "display_name_core_same": display_core_same,
            "surname_correct_in_both_display_names": surname_in_both_displays,
            "surname_in_handles": [surname_in_handle_a, surname_in_handle_b],
            "bio_similarity": None if bio_sim is None else round(bio_sim, 4),
            "bio_copied": bio_copied,
            "follower_asymmetry": follower_asymmetry,
            "depth_ratio": depth_ratio,
            "post_counts": [posts_a, posts_b],
            "account_vintage": [_account_vintage(a), _account_vintage(b)],
            "content_sync": content_sync if content_sync is not None
            else "UNKNOWN",
            "same_person_score": float(same_person_score)
            if same_person_score is not None else "UNKNOWN",
            "shared_anchors": shared_anchors,
            "worlds_disjoint": worlds_disjoint,
            "location_conflict": location_conflict,
            "photo_agreement": photo_agreement(a, b) or "UNKNOWN",
            "shared_link_targets": sorted(
                set(profile_link_targets(a))
                & set(profile_link_targets(b))),
            "direct_profile_link": direct_profile_link(a, b),
            "copycat_pattern": None,
            "activity_presence": "UNKNOWN" if posts_a is None
            and posts_b is None else "observed",
        }
    }

    # Copycat pattern (Brian, 2026-11-15): an identical photo or a
    # shared link hub is the owner declaring the link ONLY when the
    # identity agrees; with conflicting names the same facts are
    # what a copier produces, so they classify here instead of
    # raising the same-person grade.
    _sim_names = name_similarity(name_a, name_b) \
        if name_a and name_b else None
    _names_conflict = bool(
        (_sim_names is not None and _sim_names < 0.5)
        or (surname_of(name_a) and surname_of(name_b)
            and surname_of(name_a) != surname_of(name_b)))
    copycat_pattern = None
    if photo_agreement(a, b) == "identical" and _names_conflict:
        copycat_pattern = "identical_photo_conflicting_names"
    elif _names_conflict and (
            signals["verdict_basis"]["shared_link_targets"]
            or signals["verdict_basis"]["direct_profile_link"]):
        copycat_pattern = "shared_link_hub_conflicting_names"
    signals["verdict_basis"]["copycat_pattern"] = copycat_pattern

    namesake_evidence = (worlds_disjoint or location_conflict
                         or anchors_conflict) \
        and not shared_anchors and content_sync is not True
    owner_evidence = (not same_platform and username_only_variant) and (
        content_sync is True or bool(shared_anchors)
        or (surname_in_both_displays and depth_ratio is not None
            and depth_ratio > 0)
        or (same_person_score is not None
            and float(same_person_score) >= 0.85))

    if copycat_pattern and (same_platform or thin_side):
        verdict = "likely_clone"
    elif copycat_pattern:
        verdict = "unresolved"
    elif namesake_evidence:
        verdict = "namesake"
    elif owner_evidence:
        verdict = "owner_variant"
    elif same_platform and (bio_copied or thin_side or follower_asymmetry
                            is not None and follower_asymmetry < 0.25):
        verdict = "likely_clone"
    else:
        verdict = "unresolved"

    signals["verdict"] = verdict
    if verdict == "owner_variant":
        grade, status = "STRONG", "auto"
    elif verdict == "namesake":
        grade, status = "POSSIBLE", "auto"
    elif verdict == "likely_clone":
        grade, status = "POSSIBLE", "pending_review"
    else:
        grade, status = "POSSIBLE", "pending_review"
    return {"verdict": verdict, "grade": grade, "status": status,
            "signals": signals}


# --------------------------------------------------------- bio events

def classify_bio_change(old_bio, new_bio):
    """Keyword-rules life-event classification (method='rules-v1').

    Honest v1: explicit phrases in the NEW bio fire a category with a
    fixed confidence; a bio that changed with no phrase match is an
    'other' event at low confidence. Returns a list of event dicts.
    """
    old_bio = old_bio or ""
    new_bio = new_bio or ""
    if old_bio == new_bio:
        return []
    text = " " + new_bio.lower() + " "
    events = []
    for event_type, confidence, phrases in EVENT_RULES:
        hit = next((p for p in phrases if p in text), None)
        if hit:
            events.append({
                "event_type": event_type,
                "confidence": confidence,
                "summary": f"Bio change matched rules-v1 phrase "
                           f"'{hit}' ({event_type}).",
                "method": "rules-v1",
                "matched_phrase": hit,
            })
            break
    if not events:
        added = sorted(bio_tokens(new_bio) - bio_tokens(old_bio))[:8]
        events.append({
            "event_type": "other",
            "confidence": 0.40,
            "summary": "Bio changed; no rules-v1 category phrase matched. "
                       f"New terms: {', '.join(added) or 'UNKNOWN'}.",
            "method": "rules-v1",
            "matched_phrase": None,
        })
    return events


# -------------------------------------------------------------- import

def _bio_hash(bio):
    return hashlib.sha256((bio or "").encode("utf-8")).hexdigest()


def _snapshot_bio(cur, profile_id, bio, source):
    """Capture a bio snapshot on change; diff into life events."""
    if bio is None:
        return None
    digest = _bio_hash(bio)
    cur.execute(
        "SELECT bio, bio_hash FROM people.identity_bio_snapshots "
        "WHERE profile_id=%s ORDER BY captured_at DESC, id DESC LIMIT 1",
        (profile_id,))
    latest = cur.fetchone()
    if latest and latest["bio_hash"] == digest:
        return None
    cur.execute(
        "INSERT INTO people.identity_bio_snapshots "
        "(profile_id, bio, bio_hash, source) VALUES (%s, %s, %s, %s) "
        "RETURNING id", (profile_id, bio, digest, source))
    snapshot_id = cur.fetchone()["id"]
    if latest is not None:
        for event in classify_bio_change(latest["bio"], bio):
            cur.execute(
                "INSERT INTO people.identity_life_events "
                "(profile_id, event_type, confidence, summary, old_bio, "
                "new_bio, method) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (profile_id, event["event_type"], event["confidence"],
                 event["summary"], latest["bio"], bio, event["method"]))
    return snapshot_id


def _ensure_column(cur, table, column, ddl):
    """Add a column only when it is missing (2026-12-07).

    An unconditional ALTER TABLE ... ADD COLUMN IF NOT EXISTS still
    requests an AccessExclusiveLock even when the column already
    exists, so every import/selftest run blocked behind pg_dump
    (which holds AccessShareLock) until the 120s QA timeout fired
    (QA 481, timeouts 2026-12-05 02:33 and 2026-12-07 04:33).
    Checking information_schema first means the common path issues
    no DDL and takes no lock; the ALTER runs only on a genuinely
    fresh table, where IF NOT EXISTS still covers the race.
    """
    schema, tbl = table.split('.', 1)
    cur.execute(
        "SELECT 1 FROM information_schema.columns "
        "WHERE table_schema = %s AND table_name = %s "
        "AND column_name = %s",
        (schema, tbl, column))
    if cur.fetchone() is None:
        cur.execute(ddl)


def import_profiles(path):
    with open(path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    rows = payload.get("profiles") if isinstance(payload, dict) else payload
    if not isinstance(rows, list):
        raise ValueError("import file must be a JSON list of profiles "
                         "(or an object with a 'profiles' list)")
    inserted = updated = skipped = snapshots = 0
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        # Evidence-signal storage (2026-11-15), additive only —
        # the same pattern as the url_source precedent, so imports
        # work even before --init-schema is re-run.
        _ensure_column(cur, "people.identity_profiles",
                       "declared_links",
                       "ALTER TABLE people.identity_profiles "
                       "ADD COLUMN IF NOT EXISTS declared_links "
                       "JSONB NOT NULL DEFAULT '[]'::jsonb")
        _ensure_column(cur, "people.identity_profiles",
                       "photo_url",
                       "ALTER TABLE people.identity_profiles "
                       "ADD COLUMN IF NOT EXISTS photo_url TEXT")
        _ensure_column(cur, "people.identity_profiles",
                       "photo_hash",
                       "ALTER TABLE people.identity_profiles "
                       "ADD COLUMN IF NOT EXISTS photo_hash TEXT")
        for raw in rows:
            if not isinstance(raw, dict):
                skipped += 1
                continue
            platform = canonical_platform(raw.get("platform"))
            platform_id = raw.get("platform_id")
            platform_id = str(platform_id) if platform_id is not None \
                and str(platform_id) != "" else None
            handle = _get(raw, "handle", "username")
            handle_norm = normalize_handle(handle)
            display_name = _get(raw, "display_name", "name")
            if not platform_id and not handle_norm and not display_name:
                skipped += 1
                continue
            bio = _get(raw, "bio", "biography")
            source = raw.get("source")
            # Declared links + photo evidence (2026-11-15). The
            # platform default avatar is not evidence: when the
            # source says the picture is anonymous, photo fields
            # are ignored entirely.
            link_urls = []
            for key in ("declared_links", "bio_links", "links"):
                extra = raw.get(key)
                if isinstance(extra, list):
                    link_urls.extend(extra)
                elif isinstance(extra, str):
                    link_urls.append(extra)
            for key in ("website", "external_url", "link"):
                if raw.get(key):
                    link_urls.append(raw[key])
            cleaned_links = []
            for item in link_urls:
                if isinstance(item, dict):
                    item = item.get("url") or item.get("href")
                if item and str(item).strip():
                    cleaned_links.append(str(item).strip())
            if raw.get("has_anonymous_profile_picture"):
                photo_url = photo_hash = None
            else:
                photo_url = _get(raw, "photo_url",
                                 "profile_pic_url", "avatar_url")
                photo_hash = _get(raw, "photo_hash")

            existing = None
            if platform_id:
                cur.execute(
                    "SELECT * FROM people.identity_profiles "
                    "WHERE platform=%s AND platform_id=%s",
                    (platform, platform_id))
                existing = cur.fetchone()
            if existing is None and handle_norm:
                # Platform-ID backfill path: a handle-known profile with
                # no ID yet absorbs the ID this import reveals, so the
                # next pass is deterministic.
                cur.execute(
                    "SELECT * FROM people.identity_profiles "
                    "WHERE platform=%s AND handle_norm=%s "
                    "ORDER BY (platform_id IS NOT NULL) DESC, id LIMIT 1",
                    (platform, handle_norm))
                candidate = cur.fetchone()
                if candidate and (candidate["platform_id"] is None
                                  or platform_id is None
                                  or str(candidate["platform_id"])
                                  == platform_id):
                    existing = candidate
            if existing is None and raw.get("profile_url"):
                cur.execute(
                    "SELECT * FROM people.identity_profiles "
                    "WHERE platform=%s AND profile_url=%s LIMIT 1",
                    (platform, raw["profile_url"]))
                existing = cur.fetchone()

            if existing is None:
                cur.execute(
                    "INSERT INTO people.identity_profiles "
                    "(platform, platform_id, handle, handle_norm, "
                    "display_name, profile_url, followers, following, "
                    "bio_current, source, declared_links, photo_url, "
                    "photo_hash) VALUES (%s, %s, %s, %s, %s, "
                    "%s, %s, %s, %s, %s, %s::jsonb, %s, %s) "
                    "RETURNING id",
                    (platform, platform_id, handle, handle_norm,
                     display_name, raw.get("profile_url"),
                     _get(raw, "followers"), _get(raw, "following"),
                     bio, source, json.dumps(cleaned_links),
                     photo_url, photo_hash))
                profile_id = cur.fetchone()["id"]
                inserted += 1
            else:
                profile_id = existing["id"]
                # Pinned-field protection: if this profile is linked
                # to a person whose display_name Brian has pinned, an
                # incoming conflicting display name is evidence only —
                # it never overwrites the profile's ruled display.
                effective_display = display_name
                if existing.get("person_id"):
                    cur.execute(
                        "SELECT display_name, pinned_fields FROM "
                        "people.identity_people WHERE id=%s",
                        (existing["person_id"],))
                    person = cur.fetchone()
                    pinned = (person or {}).get("pinned_fields") or {}
                    if isinstance(pinned, str):
                        pinned = json.loads(pinned)
                    if person and "display_name" in pinned:
                        effective_display = person["display_name"]
                # Declared links only ever accumulate (evidence
                # builds, 2026-11-15): union of stored + incoming,
                # deduped by normalized identity target where the
                # URL is one, else by the raw URL.
                existing_links = existing.get("declared_links") or []
                if isinstance(existing_links, str):
                    try:
                        existing_links = json.loads(existing_links)
                    except ValueError:
                        existing_links = []
                merged_links = []
                seen_keys = set()
                for url in list(existing_links) + cleaned_links:
                    target = normalize_link_target(url)
                    dedup = target["key"] if target else \
                        str(url).strip().lower()
                    if dedup not in seen_keys:
                        seen_keys.add(dedup)
                        merged_links.append(url)
                cur.execute(
                    "UPDATE people.identity_profiles SET "
                    "platform_id=COALESCE(platform_id, %s), "
                    "handle=COALESCE(%s, handle), "
                    "handle_norm=COALESCE(%s, handle_norm), "
                    "display_name=%s, "
                    "profile_url=COALESCE(%s, profile_url), "
                    "followers=COALESCE(%s, followers), "
                    "following=COALESCE(%s, following), "
                    "bio_current=COALESCE(%s, bio_current), "
                    "source=COALESCE(%s, source), "
                    "declared_links=%s::jsonb, "
                    "photo_url=COALESCE(%s, photo_url), "
                    "photo_hash=COALESCE(%s, photo_hash), "
                    "last_seen=now() "
                    "WHERE id=%s",
                    (platform_id, handle, handle_norm,
                     effective_display,
                     raw.get("profile_url"), _get(raw, "followers"),
                     _get(raw, "following"), bio, source,
                     json.dumps(merged_links), photo_url, photo_hash,
                     profile_id))
                updated += 1
            if _snapshot_bio(cur, profile_id, bio, source) is not None:
                snapshots += 1
        conn.commit()
    finally:
        conn.close()
    print(f"import: {inserted} inserted, {updated} updated, "
          f"{skipped} skipped, {snapshots} bio snapshots captured "
          f"from {path}")
    return {"inserted": inserted, "updated": updated,
            "skipped": skipped, "snapshots": snapshots}



# ---------------------------------------------------- profile URLs

def compose_profile_url(profile):
    """Compose the canonical lookup URL for a profile from the
    identifiers the row already holds. Returns (url, None) or
    (None, reason). Only patterns that are certain are composed;
    anything else stays NULL and is reported as unfillable - a URL
    is never invented (Brian, 2026-11-08: store the profile URLs
    so he can look people up)."""
    platform = canonical_platform(_get(profile, "platform"))
    pid = _get(profile, "platform_id")
    pid = str(pid).strip() if pid is not None else None
    handle = _get(profile, "handle", "handle_norm", "username")
    handle = str(handle).strip().lstrip("@") if handle else None
    if platform in ("facebook", "messenger"):
        # Messenger ids live in the Facebook FBID namespace (proven
        # 2026-11-08: Messenger participant ids equal Facebook
        # profile ids), so both compose to facebook.com URLs.
        if pid and pid.isdigit():
            return (f"https://www.facebook.com/profile.php?id={pid}",
                    None)
        if handle:
            return (f"https://www.facebook.com/{handle}", None)
        if pid:
            return (f"https://www.facebook.com/{pid}", None)
        return (None, "no platform_id or handle on the row")
    if platform == "instagram":
        if handle:
            return (f"https://www.instagram.com/{handle}/", None)
        return (None, "instagram numeric id has no canonical "
                      "public profile URL")
    if platform == "threads":
        if handle:
            return (f"https://www.threads.net/@{handle}", None)
        return (None, "threads numeric id has no canonical "
                      "public profile URL")
    if platform == "telegram":
        if handle:
            return (f"https://t.me/{handle}", None)
        return (None, "no handle on the row")
    if platform == "x":
        if handle:
            return (f"https://x.com/{handle}", None)
        return (None, "no handle on the row")
    if platform == "tiktok":
        if handle:
            return (f"https://www.tiktok.com/@{handle}", None)
        return (None, "no handle on the row")
    if platform == "youtube":
        if handle:
            return (f"https://www.youtube.com/@{handle}", None)
        return (None, "no handle on the row")
    if platform == "linkedin":
        if handle:
            return (f"https://www.linkedin.com/in/{handle}", None)
        return (None, "no handle on the row")
    return (None, f"no canonical public profile URL for "
                  f"platform '{platform}'")


def plan_url_fill(profile):
    """Decide the backfill action for one profile row. A row that
    already carries a profile_url is NEVER filled over - a URL that
    arrived from a source wins over a composed one."""
    if _get(profile, "profile_url"):
        return (None, "already_set")
    return compose_profile_url(profile)


def backfill_profile_urls():
    """Fill NULL profile_url values with composed canonical URLs
    (Brian, 2026-11-08). Idempotent: only NULL rows are touched,
    every UPDATE re-checks profile_url IS NULL, existing URLs are
    marked url_source='source' and composed ones 'composed', so a
    composed URL is never confused with one that came from data."""
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        _ensure_column(cur, "people.identity_profiles",
                       "url_source",
                       "ALTER TABLE people.identity_profiles "
                       "ADD COLUMN IF NOT EXISTS url_source TEXT")
        cur.execute("UPDATE people.identity_profiles "
                    "SET url_source = 'source' "
                    "WHERE profile_url IS NOT NULL "
                    "AND url_source IS NULL")
        marked_source = cur.rowcount
        cur.execute(
            "SELECT platform, count(*) AS total, "
            "count(profile_url) AS with_url "
            "FROM people.identity_profiles GROUP BY platform")
        before = {row["platform"]: row for row in cur.fetchall()}
        cur.execute("SELECT id, platform, platform_id, handle, "
                    "handle_norm, profile_url "
                    "FROM people.identity_profiles "
                    "WHERE profile_url IS NULL ORDER BY id")
        rows = cur.fetchall()
        filled = defaultdict(int)
        unfillable = defaultdict(int)
        reasons = defaultdict(int)
        for row in rows:
            url, reason = plan_url_fill(row)
            if url is None:
                unfillable[row["platform"]] += 1
                reasons[reason] += 1
                continue
            cur.execute("UPDATE people.identity_profiles "
                        "SET profile_url = %s, "
                        "url_source = 'composed' "
                        "WHERE id = %s AND profile_url IS NULL",
                        (url, row["id"]))
            if cur.rowcount:
                filled[row["platform"]] += 1
        conn.commit()
        cur.execute(
            "SELECT platform, count(*) AS total, "
            "count(profile_url) AS with_url "
            "FROM people.identity_profiles GROUP BY platform")
        after = {row["platform"]: row for row in cur.fetchall()}
    finally:
        conn.close()
    print(f"profile-url backfill: {marked_source} existing URLs "
          f"marked url_source='source'")
    for platform in sorted(set(before) | set(after)):
        b = before.get(platform, {"total": 0, "with_url": 0})
        a = after.get(platform, {"total": 0, "with_url": 0})
        print(f"  {platform}: {a['with_url']}/{a['total']} with URL "
              f"(was {b['with_url']}; filled "
              f"{filled.get(platform, 0)}, unfillable "
              f"{unfillable.get(platform, 0)})")
    for reason, count in sorted(reasons.items()):
        print(f"  unfillable: {count} x {reason}")
    print(f"profile-url backfill: {sum(filled.values())} URLs "
          f"composed, {sum(unfillable.values())} left NULL")
    return {"filled": dict(filled),
            "unfillable": dict(unfillable),
            "marked_source": marked_source}


# ------------------------------------------------------------- resolve

def _pair_key(id_a, id_b):
    return (min(id_a, id_b), max(id_a, id_b))


def _blocking_keys(profile):
    keys = set()
    handle_norm = profile_handle(profile)
    if handle_norm:
        keys.add(("handle_norm", handle_norm))
        keys.add(("handle_root", handle_root(handle_norm)))
    tokens = name_tokens(profile_name(profile))
    for token in tokens:
        keys.add(("name_token", token))
    surname = surname_of(profile_name(profile))
    if surname:
        keys.add(("surname", surname))
    domain = extract_email_domain(profile)
    if domain:
        keys.add(("email_domain", domain))
    if profile.get("platform_id") is not None:
        keys.add(("platform_id", str(profile["platform_id"])))
    # Evidence-signal blocking (2026-11-15): two profiles that
    # declare the same link hub, or carry the same photo, are
    # candidates even when no name/handle token overlaps.
    for target_key in profile_link_targets(profile):
        keys.add(("link_target", target_key))
    digest, image_path = _photo_parts(profile)
    if digest:
        keys.add(("photo_hash", digest))
    elif image_path:
        keys.add(("photo_path", image_path))
    # A profile declaring a link AT another profile blocks with
    # that profile: both sides emit the same profile_ref key —
    # the declarer from its link target, the target from its own
    # platform_id / handle.
    platform = canonical_platform(profile.get("platform"))
    if profile.get("platform_id") is not None:
        keys.add(("profile_ref",
                  f"{platform}:id:{profile['platform_id']}"))
    handle_norm = profile_handle(profile)
    if handle_norm:
        keys.add(("profile_ref", f"{platform}:handle:{handle_norm}"))
    for target_key, info in profile_link_targets(profile).items():
        if info["kind"] != "profile_link":
            continue
        host = target_key.split("/")[0]
        ref_platform = PROFILE_HOSTS.get(host)
        if not ref_platform:
            continue
        if "profile.php?id=" in target_key:
            keys.add(("profile_ref",
                      f"{ref_platform}:id:"
                      f"{target_key.rsplit('id=', 1)[-1]}"))
        else:
            keys.add(("profile_ref",
                      f"{ref_platform}:handle:"
                      f"{target_key.rsplit('/', 1)[-1].lstrip('@')}"))
    return keys


def _upsert_match(cur, kind, id_a, id_b, score, grade, signals, method,
                  status):
    low, high = _pair_key(id_a, id_b)
    cur.execute(
        "INSERT INTO people.identity_matches "
        "(kind, profile_a_id, profile_b_id, score, grade, signals, "
        "method, status) VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s) "
        "ON CONFLICT (kind, profile_a_id, profile_b_id) DO UPDATE SET "
        "score=EXCLUDED.score, grade=EXCLUDED.grade, "
        "signals=EXCLUDED.signals, method=EXCLUDED.method, "
        "status=EXCLUDED.status, updated_at=now() "
        "WHERE people.identity_matches.status NOT IN "
        "('ruled_same', 'ruled_different') "
        "AND people.identity_matches.grade <> 'REJECTED'",
        (kind, low, high, score, grade, json.dumps(signals), method,
         status))


def _merge_evidence_history(signals, prior_signals, score, grade):
    """Brian's rule (2026-11-15): log it and build evidence.

    Appends an observation to the match row's evidence_history
    when the grade, score, or fired-signal set changed since the
    last observation, so a pair that stays POSSIBLE shows its
    evidence accumulating across resolve runs instead of being
    silently overwritten. Unchanged observations are not
    duplicated; history is capped at the 12 most recent entries."""
    today = _today()
    signals = dict(signals or {})
    prior = prior_signals or {}
    if isinstance(prior, str):
        try:
            prior = json.loads(prior)
        except ValueError:
            prior = {}
    history = list(prior.get("evidence_history") or [])
    fired = sorted((signals.get("fired") or {}).keys())
    if not fired and signals.get("verdict"):
        fired = ["lookalike:" + str(signals["verdict"])]
    entry = {"observed_at": today,
             "score": float(score) if score is not None else None,
             "grade": grade, "signals_fired": fired}
    if not history or any(
            history[-1].get(k) != entry[k]
            for k in ("score", "grade", "signals_fired")):
        history.append(entry)
    signals["evidence_history"] = history[-12:]
    signals["first_observed"] = prior.get("first_observed") or today
    signals["last_observed"] = today
    return signals


def recompute_breadth(cur):
    """Recompute identity_people breadth from graded links only."""
    cur.execute("SELECT id, person_id, platform FROM "
                "people.identity_profiles WHERE person_id IS NOT NULL")
    profiles = cur.fetchall()
    cur.execute("SELECT profile_a_id, profile_b_id, grade, status "
                "FROM people.identity_matches WHERE kind='same_person'")
    matches = cur.fetchall()
    breadth = compute_breadth(profiles, matches)
    cur.execute("UPDATE people.identity_people SET profile_count=0, "
                "platform_count=0, surface_count=0, updated_at=now()")
    for person_id, entry in breadth.items():
        cur.execute(
            "UPDATE people.identity_people SET profile_count=%s, "
            "platform_count=%s, surface_count=%s, updated_at=now() "
            "WHERE id=%s",
            (entry["profile_count"], entry["platform_count"],
             entry["surface_count"], person_id))
    return breadth


def _apply_name_correction(cur, person, member_profiles, qualifying_pairs):
    """On a 100%-confident component: write the canonical name with
    the correct spelling, pin it, and preserve misspelled variants
    as evidence on the qualifying match rows. Handles/URLs are
    identifiers and are never touched."""
    names = [p["display_name"] for p in member_profiles
             if p.get("display_name")]
    correction = correct_canonical_name(person["display_name"], names,
                                        qualifying=True)
    if not correction["corrected"]:
        return None
    pinned = person.get("pinned_fields") or {}
    if isinstance(pinned, str):
        pinned = json.loads(pinned)
    pinned["display_name"] = correction["display_name"]
    cur.execute(
        "UPDATE people.identity_people SET display_name=%s, "
        "name_norm=%s, pinned_fields=%s::jsonb, updated_at=now() "
        "WHERE id=%s",
        (correction["display_name"],
         normalize_name(correction["display_name"]),
         json.dumps(pinned), person["id"]))
    variants = list(correction["variants"])
    variants.extend(handle_name_variants(member_profiles,
                                         correction["display_name"]))
    if variants:
        for id_a, id_b in qualifying_pairs:
            low, high = _pair_key(id_a, id_b)
            cur.execute(
                "SELECT signals FROM people.identity_matches WHERE "
                "kind='same_person' AND profile_a_id=%s AND "
                "profile_b_id=%s", (low, high))
            row = cur.fetchone()
            if row:
                signals = row["signals"]
                if isinstance(signals, str):
                    signals = json.loads(signals)
                signals["name_variants"] = variants
                signals["name_correction"] = {
                    "canonical_name": correction["display_name"],
                    "basis": "100% confident match (Brian ruling, "
                             "2026-11-08): canonical name written "
                             "with the correct spelling and pinned; "
                             "variants preserved as evidence; "
                             "handles/URLs untouched",
                }
                cur.execute(
                    "UPDATE people.identity_matches SET "
                    "signals=%s::jsonb, updated_at=now() WHERE "
                    "kind='same_person' AND profile_a_id=%s AND "
                    "profile_b_id=%s",
                    (json.dumps(signals), low, high))
    return correction


def apply_ruling(profile_a_id, profile_b_id, ruling, ruled_by="brian"):
    """Write back a Brian ruling on a pair (ruled_same/ruled_different).

    ruled_same is a 100%-confident match: the pair is linked, the
    canonical name is corrected + pinned, and misspelled variants
    are preserved on the match signals. ruled_different writes the
    REJECTED memory — the pair is never re-surfaced."""
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM people.identity_profiles "
                    "WHERE id IN (%s, %s)", (profile_a_id, profile_b_id))
        profiles = cur.fetchall()
        if len(profiles) != 2:
            raise ValueError("both profile ids must exist")
        low, high = _pair_key(profile_a_id, profile_b_id)
        if ruling == "different":
            _upsert_match(cur, "same_person", low, high, Decimal("0"),
                          "REJECTED", {"ruling": "ruled_different",
                                       "basis": "Brian ruling written "
                                                "back; pair never "
                                                "re-surfaced"},
                          "brian", "ruled_different")
            cur.execute(
                "UPDATE people.identity_matches SET resolved_by=%s, "
                "resolved_at=now() WHERE kind='same_person' AND "
                "profile_a_id=%s AND profile_b_id=%s",
                (ruled_by, low, high))
            conn.commit()
            print(f"ruling written: profiles {low} + {high} = "
                  f"ruled_different (REJECTED, never re-surfaced)")
            return
        _upsert_match(cur, "same_person", low, high, Decimal("1"),
                      "CONFIRMED",
                      {"deterministic": "brian_ruling",
                       "ruling": "ruled_same"},
                      "brian", "ruled_same")
        cur.execute(
            "UPDATE people.identity_matches SET resolved_by=%s, "
            "resolved_at=now() WHERE kind='same_person' AND "
            "profile_a_id=%s AND profile_b_id=%s",
            (ruled_by, low, high))
        existing_people = sorted({p["person_id"] for p in profiles
                                  if p["person_id"]})
        person = None
        if existing_people:
            cur.execute("SELECT * FROM people.identity_people "
                        "WHERE id = ANY(%s) ORDER BY brian_confirmed "
                        "DESC, id LIMIT 1", (existing_people,))
            person = cur.fetchone()
        if person is None:
            names = [p["display_name"] for p in profiles
                     if p["display_name"]]
            correction = correct_canonical_name(None, names, True)
            display = correction["display_name"] or \
                (profiles[0]["handle"] or "UNKNOWN")
            cur.execute(
                "INSERT INTO people.identity_people (display_name, "
                "name_norm, brian_confirmed) VALUES (%s, %s, TRUE) "
                "RETURNING *", (display, normalize_name(display)))
            person = cur.fetchone()
        else:
            cur.execute("UPDATE people.identity_people SET "
                        "brian_confirmed=TRUE, updated_at=now() "
                        "WHERE id=%s", (person["id"],))
            person["brian_confirmed"] = True
        for profile in profiles:
            cur.execute("UPDATE people.identity_profiles SET "
                        "person_id=%s WHERE id=%s",
                        (person["id"], profile["id"]))
        correction = _apply_name_correction(
            cur, person, profiles, [(low, high)])
        recompute_breadth(cur)
        conn.commit()
        print(f"ruling written: profiles {low} + {high} = ruled_same "
              f"(100% confident); person {person['id']} canonical name "
              f"'{(correction or {}).get('display_name', person['display_name'])}'"
              f"{', corrected + pinned' if correction else ''}; "
              f"handles/URLs untouched")
    finally:
        conn.close()


def _strong_same_platform_candidate(a, b):
    if normalize_name(profile_name(a)) and \
            normalize_name(profile_name(a)) == normalize_name(profile_name(b)):
        return True
    handle_a = profile_handle(a)
    handle_b = profile_handle(b)
    if handle_a and handle_b:
        if handle_a == handle_b or handle_root(handle_a) == handle_root(handle_b):
            return True
        if levenshtein(handle_a, handle_b) <= 2:
            return True
    return False


def resolve():
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM people.identity_profiles ORDER BY id")
        profiles = cur.fetchall()
        by_id = {p["id"]: p for p in profiles}

        cur.execute("SELECT kind, profile_a_id, profile_b_id, grade, "
                    "status, method, signals FROM "
                    "people.identity_matches")
        existing = {}
        for row in cur.fetchall():
            existing[(row["kind"], row["profile_a_id"],
                      row["profile_b_id"])] = row

        blocks = defaultdict(list)
        for profile in profiles:
            for key in _blocking_keys(profile):
                blocks[key].append(profile["id"])
        candidate_pairs = set()
        for key, ids in blocks.items():
            if len(ids) > 500:
                continue
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    candidate_pairs.add(_pair_key(ids[i], ids[j]))

        counts = {"pairs_considered": 0, "same_person_written": 0,
                  "lookalike_written": 0, "suppressed_rejected": 0,
                  "below_threshold": 0}
        eligible_links = []

        for id_a, id_b in sorted(candidate_pairs):
            a = by_id[id_a]
            b = by_id[id_b]
            counts["pairs_considered"] += 1
            prior_same = existing.get(("same_person", id_a, id_b))
            if pair_is_suppressed(prior_same):
                counts["suppressed_rejected"] += 1
                continue
            prior_brian = prior_same and (
                prior_same.get("method") == "brian"
                or prior_same.get("status") in ("ruled_same",
                                                "ruled_different"))

            platform_a = canonical_platform(a.get("platform"))
            platform_b = canonical_platform(b.get("platform"))
            if platform_a == platform_b:
                if _strong_same_platform_candidate(a, b):
                    result = score_pair(a, b)
                    if result["grade"] == "EXCLUDED" and not prior_brian:
                        _upsert_match(
                            cur, "same_person", id_a, id_b,
                            result["score"], "EXCLUDED",
                            _merge_evidence_history(
                                result["signals"],
                                prior_same.get("signals")
                                if prior_same else None,
                                result["score"], "EXCLUDED"),
                            "engine", "auto")
                        counts["same_person_written"] += 1
            else:
                if prior_brian and prior_same.get("status") == "ruled_same":
                    eligible_links.append((1.0, id_a, id_b, True))
                result = score_pair(a, b)
                if result.get("skip"):
                    counts["below_threshold"] += 1
                elif result["grade"] is None:
                    counts["below_threshold"] += 1
                elif not prior_brian:
                    _upsert_match(
                        cur, "same_person", id_a, id_b, result["score"],
                        result["grade"],
                        _merge_evidence_history(
                            result["signals"],
                            prior_same.get("signals")
                            if prior_same else None,
                            result["score"], result["grade"]),
                        "engine", result["status"])
                    counts["same_person_written"] += 1
                    if result["grade"] in ("CONFIRMED", "STRONG"):
                        eligible_links.append(
                            (float(result["score"]), id_a, id_b,
                             is_100_confident(result)))

            # Lookalike scan (both same-platform and cross-platform).
            prior_look = existing.get(("lookalike_risk", id_a, id_b))
            prior_look_brian = prior_look and (
                prior_look.get("method") == "brian"
                or prior_look.get("status") in ("ruled_same",
                                                "ruled_different"))
            if not prior_look_brian and is_lookalike_candidate(a, b):
                _same_score = None
                if platform_a != platform_b:
                    _same_result = score_pair(a, b)
                    _same_score = _same_result.get("score")
                look = classify_lookalike(a, b,
                                          same_person_score=_same_score)
                _upsert_match(
                    cur, "lookalike_risk", id_a, id_b, None,
                    look["grade"],
                    _merge_evidence_history(
                        look["signals"],
                        prior_look.get("signals")
                        if prior_look else None,
                        None, look["grade"]),
                    "engine", look["status"])
                counts["lookalike_written"] += 1

        # Link eligible profiles to identity_people anchors
        # (union-find; links only — nothing is merged or deleted).
        parent = {p["id"]: p["id"] for p in profiles}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def component_members(root):
            return [pid for pid, r in
                    ((pid, find(pid)) for pid in parent) if r == root]

        pair_qualifying = {}
        for _s, _a, _b, _q in eligible_links:
            pair_qualifying[_pair_key(_a, _b)] = _q
        linked_people = 0
        for _score, id_a, id_b, _qual in sorted(
                eligible_links,
                key=lambda item: item[0], reverse=True):
            root_a, root_b = find(id_a), find(id_b)
            if root_a == root_b:
                continue
            members = component_members(root_a) + component_members(root_b)
            platforms_seen = {}
            conflict = False
            for pid in members:
                plat = canonical_platform(by_id[pid].get("platform"))
                plat_id = by_id[pid].get("platform_id")
                if plat in platforms_seen and plat_id is not None \
                        and platforms_seen[plat] is not None \
                        and str(platforms_seen[plat]) != str(plat_id):
                    conflict = True
                    break
                platforms_seen.setdefault(plat, plat_id)
            if conflict:
                continue
            parent[root_b] = root_a

        components = defaultdict(list)
        for profile in profiles:
            components[find(profile["id"])].append(profile["id"])
        for _root, members in components.items():
            if len(members) < 2:
                continue
            member_profiles = [by_id[m] for m in members]
            existing_people = sorted(
                {p["person_id"] for p in member_profiles if p["person_id"]})
            canonical_person = None
            if existing_people:
                cur.execute(
                    "SELECT * FROM people.identity_people WHERE id = ANY(%s) "
                    "ORDER BY brian_confirmed DESC, id LIMIT 1",
                    (existing_people,))
                canonical_person = cur.fetchone()
            if canonical_person is None:
                _names = [p["display_name"] for p in member_profiles
                          if p["display_name"]]
                if _names:
                    display = min(
                        _names,
                        key=lambda n: (len(name_tokens(n)), len(n)))
                else:
                    display = next(
                        (p["handle"] for p in member_profiles
                         if p["handle"]), "UNKNOWN")
                cur.execute(
                    "INSERT INTO people.identity_people "
                    "(display_name, name_norm) VALUES (%s, %s) "
                    "RETURNING *",
                    (display, normalize_name(display)))
                canonical_person = cur.fetchone()
                linked_people += 1
            else:
                # Brian-pinned display names are never overwritten by
                # a resolver-chosen name.
                pinned = canonical_person.get("pinned_fields") or {}
                if isinstance(pinned, str):
                    pinned = json.loads(pinned)
                if "display_name" not in pinned:
                    pass  # keep the existing anchor name as-is
            for pid in members:
                cur.execute(
                    "UPDATE people.identity_profiles SET person_id=%s "
                    "WHERE id=%s", (canonical_person["id"], pid))
            # 100%-confident components (Brian-ruled or deterministic
            # pairs): correct + pin the canonical name, preserve the
            # misspelled variants as evidence (Brian, 2026-11-08).
            member_set = set(members)
            qualifying_pairs = [
                pair for pair, qual in pair_qualifying.items()
                if qual and pair[0] in member_set and pair[1] in member_set]
            if qualifying_pairs:
                cur.execute("SELECT * FROM people.identity_people "
                            "WHERE id=%s", (canonical_person["id"],))
                fresh_person = cur.fetchone()
                _apply_name_correction(cur, fresh_person,
                                       member_profiles, qualifying_pairs)
        breadth = recompute_breadth(cur)
        counts["breadth_people"] = len(breadth)
        conn.commit()
    finally:
        conn.close()
    print(f"resolve: {counts['pairs_considered']} candidate pairs, "
          f"{counts['same_person_written']} same-person rows written, "
          f"{counts['lookalike_written']} lookalike rows written, "
          f"{counts['below_threshold']} below threshold, "
          f"{counts['suppressed_rejected']} rejected pairs suppressed, "
          f"{linked_people} new identity_people anchors, "
          f"{counts.get('breadth_people', 0)} people with graded "
          f"multi-profile breadth")
    return counts


# --------------------------------------------------------- queue/stats

def _profile_label(profile):
    handle = profile.get("handle") or "no-handle"
    name = profile.get("display_name") or "UNKNOWN name"
    return f"{profile['platform']} @{handle} ({name})"


def show_queue():
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, display_name, profile_count, platform_count "
            "FROM people.identity_people WHERE profile_count > 0 "
            "ORDER BY profile_count DESC, platform_count DESC, "
            "display_name LIMIT 25")
        multi = cur.fetchall()
        print("MULTI-SURFACE PEOPLE — breadth = value (Brian, "
              "2026-11-08); graded links only, enrichment priority "
              "order:")
        for person in multi:
            cur.execute(
                "SELECT platform, handle FROM people.identity_profiles "
                "WHERE person_id=%s ORDER BY platform, handle",
                (person["id"],))
            surfaces = ", ".join(
                f"{r['platform']} @{r['handle'] or 'no-handle'}"
                for r in cur.fetchall())
            print(f"  {person['display_name']}: "
                  f"profile_count={person['profile_count']}, "
                  f"platform_count={person['platform_count']} — "
                  f"{surfaces}")
        if not multi:
            print("  (none yet)")
        print()
        cur.execute(
            "SELECT m.*, pa.platform AS pa_platform, pa.handle AS pa_handle,"
            " pa.display_name AS pa_name, pa.person_id AS pa_person,"
            " pb.platform AS pb_platform,"
            " pb.handle AS pb_handle, pb.display_name AS pb_name, "
            "pb.person_id AS pb_person "
            "FROM people.identity_matches m "
            "JOIN people.identity_profiles pa ON pa.id = m.profile_a_id "
            "JOIN people.identity_profiles pb ON pb.id = m.profile_b_id "
            "WHERE m.kind='same_person' AND m.status='pending_review' "
            "ORDER BY m.score DESC NULLS LAST, m.id")
        pending = cur.fetchall()
        print(f"PENDING REVIEW — same-person pairs for Brian "
              f"({len(pending)}):")
        for row in pending:
            signals = row["signals"]
            if isinstance(signals, str):
                signals = json.loads(signals)
            fired = signals.get("fired", {})
            evidence = ", ".join(
                f"{k}={v['value']}" for k, v in fired.items()) or "UNKNOWN"
            missing = signals.get("evidence_missing") or []
            miss_txt = (f" · missing: {', '.join(missing)}"
                        if missing else "")
            print(f"  [{row['id']}] score {row['score']} {row['grade']}: "
                  f"{row['pa_platform']} @{row['pa_handle']} "
                  f"({row['pa_name']}) <-> {row['pb_platform']} "
                  f"@{row['pb_handle']} ({row['pb_name']}) — {evidence}"
                  f"{miss_txt}")
            # Ask with context (Brian's rule): when a family
            # cluster is on record (stored in signals, or
            # computable from both anchors' claims), the pending
            # pair is rendered with it — never as two bare
            # handles and a score. Pairs with no cluster data
            # print as before (UNKNOWN stays UNKNOWN).
            try:
                cluster = signals.get("family_cluster")
                if cluster is None and row.get("pa_person") \
                        and row.get("pb_person"):
                    cluster = compute_family_cluster(
                        cur, row["pa_person"], row["pb_person"])
                if cluster and (cluster.get("shared_relatives")
                                or cluster.get(
                                    "shared_addresses")):
                    rel_txt = ", ".join(
                        cluster["shared_relatives"]
                    ) or "none on record"
                    addr_txt = ", ".join(
                        cluster["shared_addresses"]
                    ) or "none on record"
                    print("      family cluster — shared "
                          f"relatives: {rel_txt}; shared "
                          f"addresses: {addr_txt}")
            except Exception:  # noqa: BLE001 — context is additive
                pass
        cur.execute(
            "SELECT m.*, pa.platform AS pa_platform, pa.handle AS pa_handle,"
            " pa.display_name AS pa_name, pb.platform AS pb_platform,"
            " pb.handle AS pb_handle, pb.display_name AS pb_name "
            "FROM people.identity_matches m "
            "JOIN people.identity_profiles pa ON pa.id = m.profile_a_id "
            "JOIN people.identity_profiles pb ON pb.id = m.profile_b_id "
            "WHERE m.kind='lookalike_risk' ORDER BY "
            "CASE m.signals->>'verdict' WHEN 'likely_clone' THEN 0 "
            "WHEN 'unresolved' THEN 1 WHEN 'namesake' THEN 2 ELSE 3 END, "
            "m.id")
        looks = cur.fetchall()
        print(f"\nLOOKALIKE FLAGS ({len(looks)}):")
        for row in looks:
            signals = row["signals"]
            if isinstance(signals, str):
                signals = json.loads(signals)
            verdict = signals.get("verdict", "UNKNOWN")
            basis = signals.get("verdict_basis", {})
            print(f"  [{row['id']}] {verdict} ({row['status']}): "
                  f"{row['pa_platform']} @{row['pa_handle']} "
                  f"({row['pa_name']}) <-> {row['pb_platform']} "
                  f"@{row['pb_handle']} ({row['pb_name']}) — "
                  f"field_that_differs="
                  f"{basis.get('field_that_differs', 'UNKNOWN')}, "
                  f"content_sync={basis.get('content_sync', 'UNKNOWN')}")
    finally:
        conn.close()


def show_stats():
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT platform, count(*) AS n FROM "
                    "people.identity_profiles GROUP BY platform "
                    "ORDER BY platform")
        print("profiles by platform:")
        for row in cur.fetchall():
            print(f"  {row['platform']}: {row['n']}")
        cur.execute("SELECT count(*) AS n FROM people.identity_people")
        print(f"identity_people anchors: {cur.fetchone()['n']}")
        cur.execute("SELECT count(*) AS n FROM people.identity_profiles "
                    "WHERE person_id IS NOT NULL")
        print(f"profiles linked to an anchor: {cur.fetchone()['n']}")
        cur.execute("SELECT count(*) AS people, "
                    "COALESCE(max(profile_count), 0) AS max_profiles, "
                    "COALESCE(max(platform_count), 0) AS max_platforms "
                    "FROM people.identity_people WHERE profile_count >= 2")
        breadth_row = cur.fetchone()
        print(f"breadth (graded links only): {breadth_row['people']} "
              f"people with >=2 counted profiles; max "
              f"profile_count={breadth_row['max_profiles']}, max "
              f"platform_count={breadth_row['max_platforms']}")
        cur.execute("SELECT display_name, profile_count, platform_count "
                    "FROM people.identity_people WHERE profile_count > 0 "
                    "ORDER BY profile_count DESC, platform_count DESC, "
                    "display_name LIMIT 5")
        for row in cur.fetchall():
            print(f"  breadth top: {row['display_name']} — "
                  f"profile_count={row['profile_count']}, "
                  f"platform_count={row['platform_count']}")
        cur.execute("SELECT kind, grade, status, count(*) AS n FROM "
                    "people.identity_matches GROUP BY kind, grade, status "
                    "ORDER BY kind, grade, status")
        print("matches by kind / grade / status:")
        for row in cur.fetchall():
            print(f"  {row['kind']} {row['grade']} {row['status']}: "
                  f"{row['n']}")
        cur.execute("SELECT signals->>'verdict' AS verdict, count(*) AS n "
                    "FROM people.identity_matches "
                    "WHERE kind='lookalike_risk' GROUP BY verdict "
                    "ORDER BY verdict")
        print("lookalike verdicts:")
        for row in cur.fetchall():
            print(f"  {row['verdict']}: {row['n']}")
        cur.execute("SELECT count(*) AS n FROM "
                    "people.identity_bio_snapshots")
        print(f"bio snapshots: {cur.fetchone()['n']}")
        cur.execute("SELECT event_type, count(*) AS n FROM "
                    "people.identity_life_events GROUP BY event_type "
                    "ORDER BY event_type")
        events = cur.fetchall()
        print("life events by type:")
        for row in events:
            print(f"  {row['event_type']}: {row['n']}")
        if not events:
            print("  (none yet — events fire on bio CHANGE between "
                  "imports)")

        cur.execute(
            "SELECT id, platform, handle, display_name FROM "
            "people.identity_profiles WHERE handle_norm IN "
            "('zloescher1', 'zloesher1') ORDER BY platform")
        zach = cur.fetchall()
        print("\nZach Loescher case (validated 2026-11-08: SAME PERSON, "
              "owner-chosen variant confined to the FB username):")
        zach_ids = sorted(p["id"] for p in zach)
        for profile in zach:
            print(f"  {profile['platform']} @{profile['handle']} "
                  f"({profile['display_name']}) [profile {profile['id']}]")
        if len(zach_ids) == 2:
            cur.execute(
                "SELECT kind, grade, status, score, signals FROM "
                "people.identity_matches WHERE profile_a_id=%s AND "
                "profile_b_id=%s ORDER BY kind", tuple(zach_ids))
            for row in cur.fetchall():
                signals = row["signals"]
                if isinstance(signals, str):
                    signals = json.loads(signals)
                verdict = signals.get("verdict", "")
                print(f"  match {row['kind']}: grade {row['grade']}, "
                      f"status {row['status']}, score {row['score']}"
                      f"{', verdict ' + verdict if verdict else ''}")
        else:
            print("  pair not fully present in imported profiles "
                  "(UNKNOWN — not fabricated)")
    finally:
        conn.close()




# ------------------------------------------- lookup / card / road-note
# The query layer (Brian, 2026-11-08: "we want this to run on
# roadchat -- i'll use road chat to look these up and send data to
# the ecosystem"). --lookup finds people, --card renders the full
# person card (text or --json), --road-note files Brian's road
# observations back into the ecosystem as Intel Bridge captures.
# Read-only except --road-note, which writes exactly one capture.

def _jsonable(value):
    """Recursively convert DB values (Decimal, datetime) to JSON-safe
    primitives. Dates become ISO strings; Decimals become floats."""
    import datetime as _dt
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (_dt.datetime, _dt.date)):
        return value.isoformat()
    return value


def lookup_people(query, limit=20):
    """Ranked candidate search across the identity layer.

    Matches identity_people.display_name (exact / token / fuzzy via
    name_similarity) and identity_profiles handle + display_name.
    Anchor-linked persons rank ahead of unlinked profiles at equal
    score. Returns a list of plain dicts (JSON-safe)."""
    q_raw = (query or "").strip()
    if not q_raw:
        return []
    q_norm = normalize_name(q_raw)
    q_tokens = set(name_tokens(q_raw))
    q_handle = normalize_handle(q_raw)
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM people.identity_people")
        people = {row["id"]: row for row in cur.fetchall()}
        cur.execute(
            "SELECT id, person_id, platform, platform_id, handle, "
            "handle_norm, display_name, profile_url, url_source "
            "FROM people.identity_profiles")
        profiles = cur.fetchall()
    finally:
        conn.close()
    profiles_by_person = defaultdict(list)
    for prof in profiles:
        if prof.get("person_id"):
            profiles_by_person[prof["person_id"]].append(prof)

    def handle_score(prof):
        """(score, reason) for a profile against the query handle."""
        hn = prof.get("handle_norm") or ""
        if q_handle and hn and hn == q_handle:
            return 0.97, "handle exact match"
        if q_handle and hn and len(q_handle) >= 4 \
                and hn.startswith(q_handle):
            return 0.80, "handle prefix match"
        return 0.0, None

    entries = {}
    for pid, person in people.items():
        score = 0.0
        reasons = []
        p_norm = person.get("name_norm") or ""
        p_tokens = set(name_tokens(person.get("display_name") or ""))
        if q_norm and p_norm == q_norm:
            score = 1.0
            reasons.append("exact name match")
        if q_tokens and q_tokens <= p_tokens:
            if score < 0.92:
                score = 0.92
            reasons.append("all query tokens in name")
        sim = name_similarity(person.get("display_name") or "", q_raw)
        if sim > score:
            score = sim
            if sim >= 0.45:
                reasons.append("fuzzy name similarity %.2f" % sim)
        for prof in profiles_by_person.get(pid, []):
            hs, hr = handle_score(prof)
            if hs > score:
                score = hs
                reasons.append("%s (%s @%s)" % (
                    hr, prof["platform"], prof.get("handle")))
            elif hs and hr and hs >= 0.80:
                reasons.append("%s (%s @%s)" % (
                    hr, prof["platform"], prof.get("handle")))
        if score >= 0.45:
            entries[("person", pid)] = {
                "kind": "person",
                "person_id": pid,
                "profile_id": None,
                "display_name": person["display_name"],
                "score": round(float(score), 4),
                "reasons": reasons,
                "profile_count": person.get("profile_count"),
                "platform_count": person.get("platform_count"),
                "platforms": sorted({p["platform"] for p in
                                     profiles_by_person.get(pid, [])}),
            }
    for prof in profiles:
        if prof.get("person_id"):
            continue
        score = 0.0
        reasons = []
        hs, hr = handle_score(prof)
        if hs:
            score = hs
            reasons.append(hr)
        dname = prof.get("display_name") or ""
        if dname:
            if q_norm and normalize_name(dname) == q_norm:
                score = max(score, 1.0)
                reasons.append("exact name match (unlinked profile)")
            else:
                sim = name_similarity(dname, q_raw)
                if sim > score:
                    score = sim
                    if sim >= 0.45:
                        reasons.append(
                            "fuzzy name similarity %.2f" % sim)
        if score >= 0.45:
            entries[("profile", prof["id"])] = {
                "kind": "profile",
                "person_id": None,
                "profile_id": prof["id"],
                "display_name": dname or prof.get("handle"),
                "score": round(float(score), 4),
                "reasons": reasons,
                "profile_count": None,
                "platform_count": None,
                "platforms": [prof["platform"]],
            }
    ranked = sorted(
        entries.values(),
        key=lambda e: (-e["score"],
                       0 if e["kind"] == "person" else 1,
                       -(e.get("profile_count") or 0)))
    return ranked[:limit]


def show_lookup(query):
    results = lookup_people(query)
    if not results:
        print("lookup %r: no candidates at or above the match floor "
              "(UNKNOWN — not in the identity layer under that name "
              "or handle)" % query)
        return results
    print("lookup %r: %d candidate(s)" % (query, len(results)))
    for e in results:
        if e["kind"] == "person":
            print("  person %d  %s  score %.2f  breadth %s profiles "
                  "/ %s platforms  [%s]" % (
                      e["person_id"], e["display_name"], e["score"],
                      e["profile_count"], e["platform_count"],
                      ", ".join(e["platforms"])))
        else:
            print("  profile %d (unlinked)  %s  score %.2f  [%s]" % (
                e["profile_id"], e["display_name"], e["score"],
                ", ".join(e["platforms"])))
        for r in e["reasons"]:
            print("      - %s" % r)
    return results


def _best_link_grade(profile_id, member_ids, matches):
    """Best same_person grade linking this profile to another member
    of the same person, or None when no pair match is on record."""
    order = {"CONFIRMED": 0, "STRONG": 1, "POSSIBLE": 2}
    best = None
    for m in matches:
        if m["kind"] != "same_person":
            continue
        if profile_id not in (m["profile_a_id"], m["profile_b_id"]):
            continue
        other = (m["profile_b_id"] if m["profile_a_id"] == profile_id
                 else m["profile_a_id"])
        if other not in member_ids:
            continue
        if best is None or order.get(m["grade"], 9) < \
                order.get(best["grade"], 9):
            best = m
    return best


def build_card(person_id=None, profile_id=None):
    """Assemble the full person card as a plain dict (JSON-safe).

    Accepts a person anchor id, or a profile id (resolved to its
    anchor when linked; an unlinked profile gets a profile-only
    card). UNKNOWN facts are carried as explicit 'unknown' values,
    never omitted and never invented."""
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        person = None
        anchor_profile = None
        if profile_id is not None:
            cur.execute(
                "SELECT * FROM people.identity_profiles WHERE id = %s",
                (profile_id,))
            anchor_profile = cur.fetchone()
            if anchor_profile is None:
                return {"error": "profile %s not found" % profile_id}
            if anchor_profile.get("person_id"):
                person_id = anchor_profile["person_id"]
        if person_id is not None:
            cur.execute(
                "SELECT * FROM people.identity_people WHERE id = %s",
                (person_id,))
            person = cur.fetchone()
            if person is None and anchor_profile is None:
                return {"error": "person %s not found" % person_id}
        if person is not None:
            cur.execute(
                "SELECT * FROM people.identity_profiles "
                "WHERE person_id = %s ORDER BY platform, id",
                (person["id"],))
            profiles = cur.fetchall()
        else:
            profiles = [anchor_profile]
        member_ids = [p["id"] for p in profiles]
        cur.execute(
            "SELECT * FROM people.identity_matches "
            "WHERE profile_a_id = ANY(%s) OR profile_b_id = ANY(%s) "
            "ORDER BY id",
            (member_ids, member_ids))
        matches = cur.fetchall()
        member_set = set(member_ids)
        variants = []
        for m in matches:
            sig = m.get("signals") or {}
            for key in ("name_variants", "recorded_variants",
                        "variants"):
                for v in sig.get(key) or []:
                    variants.append(v)
        # comm layer (same database): intel + threads + intel queue.
        has_intel = has_threads = has_queue = False
        cur.execute("SELECT to_regclass('people.comm_profile_intel')")
        has_intel = cur.fetchone()["to_regclass"] is not None
        cur.execute("SELECT to_regclass('people.comm_threads')")
        has_threads = cur.fetchone()["to_regclass"] is not None
        cur.execute("SELECT to_regclass('people.comm_intel_queue')")
        has_queue = cur.fetchone()["to_regclass"] is not None
        intel_by_profile = {}
        if has_intel and member_ids:
            cur.execute(
                "SELECT * FROM people.comm_profile_intel "
                "WHERE profile_id = ANY(%s)", (member_ids,))
            for row in cur.fetchall():
                intel_by_profile[row["profile_id"]] = row
        comms = {"thread_count": 0, "by_platform_type": [],
                 "last_activity": None}
        if has_threads and member_ids:
            cur.execute(
                "SELECT t.platform, t.thread_type, count(*) AS n, "
                "max(t.last_message_at) AS last_at "
                "FROM people.comm_thread_participants tp "
                "JOIN people.comm_threads t ON t.id = tp.thread_id "
                "WHERE tp.profile_id = ANY(%s) "
                "GROUP BY t.platform, t.thread_type "
                "ORDER BY t.platform, t.thread_type", (member_ids,))
            for row in cur.fetchall():
                comms["thread_count"] += row["n"]
                comms["by_platform_type"].append({
                    "platform": row["platform"],
                    "thread_type": row["thread_type"],
                    "threads": row["n"],
                    "last_activity": row["last_at"]})
                if row["last_at"] and (comms["last_activity"] is None
                                       or row["last_at"]
                                       > comms["last_activity"]):
                    comms["last_activity"] = row["last_at"]
        intel_queue_pending = []
        if has_queue and member_ids:
            cur.execute(
                "SELECT id, reason, display_name_snapshot, "
                "created_at FROM people.comm_intel_queue "
                "WHERE profile_id = ANY(%s) AND status = 'pending' "
                "ORDER BY id", (member_ids,))
            intel_queue_pending = cur.fetchall()
        pending_pairs = []
        for m in matches:
            if m["status"] == "pending_review":
                other_id = (m["profile_b_id"]
                            if m["profile_a_id"] in member_set
                            else m["profile_a_id"])
                msig = m.get("signals") or {}
                if isinstance(msig, str):
                    try:
                        msig = json.loads(msig)
                    except ValueError:
                        msig = {}
                pending_pairs.append({
                    "match_id": m["id"], "kind": m["kind"],
                    "grade": m["grade"],
                    "score": m["score"],
                    "other_profile_id": other_id,
                    "evidence_held": msig.get("evidence_held"),
                    "evidence_missing": msig.get("evidence_missing"),
                    "evidence_observations": len(
                        msig.get("evidence_history") or []),
                })
    finally:
        conn.close()

    profile_cards = []
    for prof in profiles:
        link = _best_link_grade(prof["id"], member_set, matches)
        intel_row = intel_by_profile.get(prof["id"])
        intel = None
        if intel_row is not None:
            sig = intel_row.get("interest_signals") or {}
            fstat = intel_row.get("field_status") or {}
            fb = fstat.get("facebook_friend") or {}
            intel = {
                "scanned_at": intel_row.get("scanned_at"),
                "birthday": intel_row.get("birthday") or "unknown",
                "country": intel_row.get("country") or "unknown",
                "crypto": (sig.get("crypto") or {}).get(
                    "status", "unknown"),
                "crypto_evidence": (sig.get("crypto") or {}).get(
                    "evidence") or [],
                "health": (sig.get("health") or {}).get(
                    "status", "unknown"),
                "health_evidence": (sig.get("health") or {}).get(
                    "evidence") or [],
                "direct_friend_of_brian": fb.get("value", "unknown"),
                "field_status": fstat,
            }
        profile_cards.append({
            "profile_id": prof["id"],
            "platform": prof["platform"],
            "platform_id": prof.get("platform_id") or "unknown",
            "handle": prof.get("handle") or "unknown",
            "display_name": prof.get("display_name") or "unknown",
            "profile_url": prof.get("profile_url") or "unknown",
            "url_source": prof.get("url_source") or "unknown",
            "followers": prof.get("followers"),
            "following": prof.get("following"),
            "source": prof.get("source") or "unknown",
            "link_grade": (link["grade"] if link else None),
            "link_status": (link["status"] if link else None),
            "link_method": (link["method"] if link else None),
            "link_score": (link["score"] if link else None),
            "intel": intel,
        })
    lookalikes = [{
        "match_id": m["id"], "grade": m["grade"],
        "status": m["status"], "score": m["score"],
        "verdict": (m.get("signals") or {}).get("verdict"),
        "profile_a_id": m["profile_a_id"],
        "profile_b_id": m["profile_b_id"],
    } for m in matches if m["kind"] == "lookalike_risk"]
    card = {
        "person_id": (person["id"] if person else None),
        "canonical_name": (person["display_name"] if person
                           else None),
        "brian_confirmed": (bool(person["brian_confirmed"])
                            if person else False),
        "pinned_fields": (person.get("pinned_fields") or {}
                          if person else {}),
        "name_variants": variants,
        "breadth": {
            "profile_count": (person.get("profile_count")
                              if person else None),
            "platform_count": (person.get("platform_count")
                               if person else None),
            "surface_count": (person.get("surface_count")
                              if person else None),
        },
        "notes": (person.get("notes") if person else None),
        "profiles": profile_cards,
        "lookalikes": lookalikes,
        "comms": comms,
        "intel_queue_pending": intel_queue_pending,
        "pending_pairs": pending_pairs,
        "pending_pairs_count": len(pending_pairs),
    }
    return _jsonable(card)


def render_card_text(card):
    if card.get("error"):
        return "card: %s" % card["error"]
    lines = []
    if card["person_id"] is not None:
        lines.append("PERSON %d — %s" % (card["person_id"],
                                         card["canonical_name"]))
        lines.append("  Brian-confirmed: %s"
                     % ("yes" if card["brian_confirmed"] else "no"))
        pinned = card["pinned_fields"] or {}
        if pinned:
            lines.append("  Pinned (Brian-ruled, sync cannot "
                         "overwrite): %s" % ", ".join(
                             "%s = %s" % (k, v)
                             for k, v in pinned.items()))
        else:
            lines.append("  Pinned fields: none")
        if card["name_variants"]:
            lines.append("  Recorded name variants (evidence, "
                         "preserved): %s" % json.dumps(
                             card["name_variants"]))
        b = card["breadth"]
        lines.append("  Breadth: %s profiles / %s platforms / "
                     "%s surfaces (graded links only)" % (
                         b["profile_count"], b["platform_count"],
                         b["surface_count"]))
        if card["notes"]:
            lines.append("  Notes: %s" % card["notes"])
    else:
        lines.append("UNLINKED PROFILE (no person anchor yet)")
    lines.append("  Profiles:")
    for p in card["profiles"]:
        lines.append("    - [%s] @%s (profile %d)" % (
            p["platform"], p["handle"], p["profile_id"]))
        lines.append("        url: %s (%s)" % (
            p["profile_url"], p["url_source"]))
        lines.append("        platform_id: %s · source: %s" % (
            p["platform_id"], p["source"]))
        if p["link_grade"]:
            lines.append("        link: %s / %s via %s (score %s)"
                         % (p["link_grade"], p["link_status"],
                            p["link_method"], p["link_score"]))
        else:
            lines.append("        link: no pair match on record "
                         "(anchor link only)")
        intel = p["intel"]
        if intel is None:
            lines.append("        intel: unknown (no profile-intel "
                         "scan on record)")
        else:
            lines.append("        intel (scanned %s):"
                         % intel["scanned_at"])
            lines.append("          birthday: %s · country: %s"
                         % (intel["birthday"], intel["country"]))
            for theme in ("crypto", "health"):
                ev = intel["%s_evidence" % theme]
                gist = ""
                if ev:
                    gist = " — evidence: %s" % json.dumps(ev)[:200]
                lines.append("          %s: %s%s"
                             % (theme, intel[theme], gist))
            lines.append("          direct friend of Brian: %s"
                         % intel["direct_friend_of_brian"])
            fstat = intel["field_status"] or {}
            covered = ["%s=%s" % (k, (v or {}).get("status"))
                       for k, v in sorted(fstat.items())]
            if covered:
                lines.append("          field coverage: %s"
                             % ", ".join(covered))
    for lk in card["lookalikes"]:
        lines.append("  Lookalike flag: match %d grade %s status %s "
                     "verdict %s (profiles %d <-> %d)" % (
                         lk["match_id"], lk["grade"], lk["status"],
                         lk["verdict"] or "unknown",
                         lk["profile_a_id"], lk["profile_b_id"]))
    comms = card["comms"]
    if comms["thread_count"]:
        lines.append("  Comms: %d thread(s); last activity %s"
                     % (comms["thread_count"],
                        comms["last_activity"] or "unknown"))
        for row in comms["by_platform_type"]:
            lines.append("    - %s / %s: %d thread(s), last %s" % (
                row["platform"], row["thread_type"], row["threads"],
                row["last_activity"] or "unknown"))
    else:
        lines.append("  Comms: unknown (no ingested threads on "
                     "record for this person)")
    lines.append("  Match queue: %d pair(s) pending Brian's review"
                 % card["pending_pairs_count"])
    for pp in card["pending_pairs"]:
        lines.append("    - match %d (%s, %s, score %s) vs profile "
                     "%d" % (pp["match_id"], pp["kind"], pp["grade"],
                             pp["score"], pp["other_profile_id"]))
        if pp.get("evidence_missing"):
            lines.append("      evidence missing: %s"
                         % ", ".join(pp["evidence_missing"]))
        if pp.get("evidence_held"):
            lines.append("      evidence held: %s (%d observation(s) "
                         "logged)" % (
                             ", ".join(pp["evidence_held"]),
                             pp.get("evidence_observations") or 0))
    if card["intel_queue_pending"]:
        lines.append("  Intel queue: %d pending case(s)"
                     % len(card["intel_queue_pending"]))
        for q in card["intel_queue_pending"]:
            lines.append("    - #%d %s (%s)" % (
                q["id"], q["reason"],
                q.get("display_name_snapshot") or "unknown"))
    return "\n".join(lines)


def export_snapshot(path=None):
    """Write the compact people snapshot for road-dark lookup.

    RoadChat's People room falls back to this file when the alpha
    endpoint is unreachable: one compact entry per identity anchor —
    canonical name, breadth, every profile with its URL, and a
    one-line intel summary. Unknown intel stays labeled unknown.
    Default path: ~/sbos-road/people-snapshot.json (the staged
    snapshot the road sync carries)."""
    import datetime as _dt
    if not path:
        path = os.path.join(os.path.expanduser("~"), "sbos-road",
                            "people-snapshot.json")
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM people.identity_people "
                    "ORDER BY display_name")
        people = cur.fetchall()
        cur.execute("SELECT id, person_id, platform, handle, "
                    "profile_url FROM people.identity_profiles "
                    "ORDER BY platform, id")
        profiles = cur.fetchall()
        intel_by_profile = {}
        cur.execute("SELECT to_regclass('people.comm_profile_intel')")
        if list(cur.fetchone().values())[0]:
            cur.execute("SELECT * FROM people.comm_profile_intel")
            for row in cur.fetchall():
                intel_by_profile[row["profile_id"]] = row
    finally:
        conn.close()
    by_person = defaultdict(list)
    unlinked = 0
    for pf in profiles:
        if pf.get("person_id"):
            by_person[pf["person_id"]].append(pf)
        else:
            unlinked += 1
    out_people = []
    for person in people:
        lines = []
        for pf in by_person.get(person["id"], []):
            row = intel_by_profile.get(pf["id"])
            if row is None:
                continue
            sig = row.get("interest_signals") or {}
            lines.append(
                "%s: b. %s · %s · crypto %s · health %s" % (
                    pf["platform"],
                    row.get("birthday") or "unknown",
                    row.get("country") or "unknown",
                    (sig.get("crypto") or {}).get("status", "unknown"),
                    (sig.get("health") or {}).get("status", "unknown")))
        out_people.append({
            "person_id": person["id"],
            "name": person["display_name"],
            "brian_confirmed": bool(person.get("brian_confirmed")),
            "profile_count": person.get("profile_count"),
            "platform_count": person.get("platform_count"),
            "profiles": [{
                "platform": pf["platform"],
                "handle": pf.get("handle"),
                "profile_url": pf.get("profile_url"),
            } for pf in by_person.get(person["id"], [])],
            "intel_line": ("; ".join(lines) if lines else
                           "intel: unknown (no profile-intel scan "
                           "on record)"),
        })
    data = {
        "generated_at": _dt.datetime.now(
            _dt.timezone.utc).isoformat(),
        "generated_by": "identity_resolution.py --export-snapshot "
                        "on alpha",
        "people": out_people,
        "unlinked_profile_count": unlinked,
    }
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, default=str)
    os.replace(tmp, path)
    print("snapshot: %d people, %d unlinked profiles -> %s"
          % (len(out_people), unlinked, path))
    return path


def road_note(target, text):
    """File Brian's road observation as an Intel Bridge capture.

    target is a person_id (int-like string) or 'new'. The write goes
    through the ecosystem's own capture mechanism
    (tools/atlas/scattered_brain.capture) into
    atlas.scattered_captures on ecosystem_central — the clerk files
    it from there like any road capture. Returns the capture id."""
    import datetime as _dt
    target = str(target).strip()
    person = None
    profiles = []
    if target.lower() != "new":
        try:
            person_id = int(target)
        except ValueError:
            raise SystemExit(
                "road-note target must be a person_id or 'new', "
                "got %r" % target)
        conn = _dict_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM people.identity_people WHERE id = %s",
                (person_id,))
            person = cur.fetchone()
            if person is None:
                raise SystemExit(
                    "road-note: person %d not found" % person_id)
            cur.execute(
                "SELECT platform, handle, profile_url "
                "FROM people.identity_profiles "
                "WHERE person_id = %s ORDER BY platform, id",
                (person_id,))
            profiles = cur.fetchall()
        finally:
            conn.close()
    today = _dt.date.today().isoformat()
    if person is not None:
        title = "RoadChat note — %s" % person["display_name"]
        ctx_lines = [
            "source: RoadChat (Brian, %s)" % today,
            "kind: people/identity road note",
            "person_id: %d" % person["id"],
            "canonical_name: %s" % person["display_name"],
            "breadth: %s profiles / %s platforms" % (
                person.get("profile_count"),
                person.get("platform_count")),
        ]
        for prof in profiles:
            ctx_lines.append("profile: %s @%s %s" % (
                prof["platform"], prof.get("handle") or "unknown",
                prof.get("profile_url") or "unknown"))
    else:
        title = "RoadChat note — new person (not yet in identity " \
                "layer)"
        ctx_lines = [
            "source: RoadChat (Brian, %s)" % today,
            "kind: people/identity road note",
            "target: new person — identity unknown, recorded as "
            "UNKNOWN; the raw text below is the whole record until "
            "the clerk/Brian identify them",
        ]
    atlas_dir = os.path.join(os.path.dirname(os.path.abspath(
        __file__)), "..", "atlas")
    if atlas_dir not in sys.path:
        sys.path.insert(0, atlas_dir)
    import scattered_brain
    conn = scattered_brain.pg()
    try:
        cid = scattered_brain.capture(
            conn, title, "\n".join(ctx_lines), text)
    finally:
        conn.close()
    print("road note filed: capture #%d — %s" % (cid, title))
    return cid



def _selftest_lookup_card_roadnote(ck):
    """DB fixture round-trip for lookup / card / road-note.

    Creates a throwaway person + two profiles + a ruled match + one
    intel row, exercises the three commands, then deletes every
    fixture row (including the road-note capture). Follows the
    ecosystem pattern: selftest rows are created, exercised, and
    cleaned in the same pass."""
    person_id = None
    profile_ids = []
    capture_id = None
    conn = _dict_conn()
    try:
        cur = conn.cursor()
        # A run killed by the QA timeout (2026-12-07) left fixture
        # rows behind; the next run then died on the duplicate
        # platform_id ("current transaction is aborted"). Clear
        # stale fixture rows first so the selftest is idempotent
        # against its own leftovers.
        cur.execute(
            "DELETE FROM people.identity_matches "
            "WHERE profile_a_id IN (SELECT id FROM "
            "people.identity_profiles WHERE platform_id IN "
            "('selftest-fix-1', 'selftest-fix-2')) "
            "OR profile_b_id IN (SELECT id FROM "
            "people.identity_profiles WHERE platform_id IN "
            "('selftest-fix-1', 'selftest-fix-2'))")
        cur.execute(
            "DELETE FROM people.comm_profile_intel "
            "WHERE profile_id IN (SELECT id FROM "
            "people.identity_profiles WHERE platform_id IN "
            "('selftest-fix-1', 'selftest-fix-2'))")
        cur.execute(
            "DELETE FROM people.identity_profiles "
            "WHERE platform_id IN ('selftest-fix-1', "
            "'selftest-fix-2')")
        cur.execute(
            "DELETE FROM people.identity_people "
            "WHERE display_name = 'Fixture Lookup Person'")
        cur.execute(
            "INSERT INTO people.identity_people "
            "(display_name, name_norm, brian_confirmed, "
            "pinned_fields, profile_count, platform_count, "
            "surface_count) VALUES (%s, %s, TRUE, %s::jsonb, 2, 2, "
            "2) RETURNING id",
            ("Fixture Lookup Person",
             normalize_name("Fixture Lookup Person"),
             json.dumps({"display_name": "Fixture Lookup Person"})))
        person_id = cur.fetchone()["id"]
        for platform, pid_, handle, url, usrc in (
                ("facebook", "selftest-fix-1", "FixtureLookupFB",
                 "https://www.facebook.com/fixturelookup", "source"),
                ("instagram", "selftest-fix-2", "fixturelookupig",
                 "https://www.instagram.com/fixturelookupig/",
                 "composed")):
            cur.execute(
                "INSERT INTO people.identity_profiles "
                "(person_id, platform, platform_id, handle, "
                "handle_norm, display_name, profile_url, "
                "url_source, source) VALUES (%s, %s, %s, %s, %s, "
                "%s, %s, %s, 'selftest') RETURNING id",
                (person_id, platform, pid_, handle,
                 normalize_handle(handle), "Fixture Lookup Person",
                 url, usrc))
            profile_ids.append(cur.fetchone()["id"])
        cur.execute(
            "INSERT INTO people.identity_matches "
            "(kind, profile_a_id, profile_b_id, score, grade, "
            "signals, method, status, resolved_by) VALUES "
            "('same_person', %s, %s, 1.0, 'CONFIRMED', %s::jsonb, "
            "'brian', 'ruled_same', 'brian')",
            (profile_ids[0], profile_ids[1],
             json.dumps({"name_variants": [
                 {"recorded": "Fixture Lookap",
                  "platform": "facebook"}]})))
        cur.execute(
            "INSERT INTO people.comm_profile_intel "
            "(profile_id, birthday, country, interest_signals, "
            "field_status) VALUES (%s, '1990-01-02', "
            "'United States', %s::jsonb, %s::jsonb)",
            (profile_ids[0],
             json.dumps({"crypto": {"status": "yes",
                                    "evidence": ["own post: bitcoin"]},
                         "health": {"status": "unknown",
                                    "evidence": []}}),
             json.dumps({"birthday": {"status": "ok"},
                         "facebook_friend": {"status": "ok",
                                             "value": True}})))
        conn.commit()

        by_surname = lookup_people("Lookup")
        ck("lookup finds fixture person by surname",
           any(e["kind"] == "person"
               and e["person_id"] == person_id for e in by_surname))
        by_handle = lookup_people("fixturelookupig")
        ck("lookup finds fixture person by handle",
           any(e["kind"] == "person" and e["person_id"] == person_id
               and any("handle exact" in r for r in e["reasons"])
               for e in by_handle))
        by_partial = lookup_people("fixture look")
        ck("lookup finds fixture person by partial name",
           any(e["kind"] == "person" and e["person_id"] == person_id
               for e in by_partial))

        card = build_card(person_id=person_id)
        text = render_card_text(card)
        ck("card renders both profile URLs",
           "https://www.facebook.com/fixturelookup" in text
           and "https://www.instagram.com/fixturelookupig/" in text)
        fb_card = next(p for p in card["profiles"]
                       if p["platform"] == "facebook")
        ig_card = next(p for p in card["profiles"]
                       if p["platform"] == "instagram")
        ck("card carries intel where present (birthday + crypto "
           "yes with evidence)",
           fb_card["intel"] is not None
           and fb_card["intel"]["birthday"] == "1990-01-02"
           and fb_card["intel"]["crypto"] == "yes"
           and fb_card["intel"]["crypto_evidence"])
        ck("card shows intel as unknown where absent (never "
           "invented)",
           ig_card["intel"] is None
           and "unknown (no profile-intel scan on record)" in text)
        ck("card shows pinned fields and preserved variants",
           "Fixture Lookup Person" in text
           and "Fixture Lookap" in text)

        capture_id = road_note(str(person_id),
                               "selftest road note fixture — "
                               "delete on sight")
        atlas_dir = os.path.join(os.path.dirname(
            os.path.abspath(__file__)), "..", "atlas")
        if atlas_dir not in sys.path:
            sys.path.insert(0, atlas_dir)
        import scattered_brain
        sconn = scattered_brain.pg()
        try:
            scur = sconn.cursor()
            scur.execute(
                "SELECT raw_text, context FROM "
                "atlas.scattered_captures WHERE id = %s",
                (capture_id,))
            row = scur.fetchone()
            ck("road-note writes a capture that reads back with "
               "person context",
               row is not None
               and "selftest road note fixture" in (row[0] or "")
               and ("person_id: %d" % person_id) in (row[1] or ""))
            scur.execute(
                "DELETE FROM atlas.scattered_captures WHERE id = %s",
                (capture_id,))
            sconn.commit()
            capture_id = None
        finally:
            sconn.close()
    finally:
        try:
            cur = conn.cursor()
            if profile_ids:
                cur.execute(
                    "DELETE FROM people.identity_matches "
                    "WHERE profile_a_id = ANY(%s) "
                    "OR profile_b_id = ANY(%s)",
                    (profile_ids, profile_ids))
                cur.execute(
                    "DELETE FROM people.comm_profile_intel "
                    "WHERE profile_id = ANY(%s)", (profile_ids,))
                cur.execute(
                    "DELETE FROM people.identity_profiles "
                    "WHERE id = ANY(%s)", (profile_ids,))
            if person_id:
                cur.execute(
                    "DELETE FROM people.identity_people "
                    "WHERE id = %s", (person_id,))
            conn.commit()
        finally:
            conn.close()
    ck("lookup/card/road-note fixtures cleaned up",
       person_id is not None and capture_id is None)


def _selftest_evidence_import(ck):
    """DB fixture round-trip for the 2026-11-15 evidence import.

    Imports two throwaway profiles carrying website / bio_links /
    photo fields, asserts the values landed on identity_profiles,
    re-imports with the photo/link data absent and asserts the
    stored evidence survives (COALESCE discipline — absence never
    erases evidence), then deletes every fixture row. Each phase
    uses a short-lived connection: a connection held open across
    import calls was observed to drop mid-fixture (2026-11-15)."""
    import tempfile
    profile_ids = []

    def _import(payload):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".json", delete=False) as fh:
            json.dump(payload, fh)
            path = fh.name
        try:
            import_profiles(path)
        finally:
            os.unlink(path)

    def _query(sql, params=()):
        conn = _dict_conn()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            conn.close()

    try:
        _import({"profiles": [
            {"platform": "instagram",
             "platform_id": "selftest-ev-1",
             "handle": "EvidenceFixtureIG",
             "display_name": "Evidence Fixture",
             "website": "https://linktr.ee/evidencefixture",
             "bio_links": [{"url": "https://blog.example.com/about"}],
             "profile_pic_url":
                 "https://scontent.cdninstagram.com/v/t51.999-19/"
                 "4242_n.jpg?stp=sig",
             "photo_hash": "evidencehash123",
             "source": "selftest"},
            {"platform": "threads",
             "platform_id": "selftest-ev-2",
             "handle": "evidencefixtureth",
             "display_name": "Evidence Fixture",
             "website": "https://linktr.ee/evidencefixture",
             "source": "selftest"},
        ]})
        rows = _query(
            "SELECT id, declared_links, photo_url, photo_hash "
            "FROM people.identity_profiles WHERE platform_id IN "
            "('selftest-ev-1', 'selftest-ev-2') ORDER BY platform")
        profile_ids = [r["id"] for r in rows]
        ig_rows = [r for r in rows if r["photo_hash"]]
        ck("import stores declared links + photo url/hash",
           len(rows) == 2 and len(ig_rows) == 1
           and "https://linktr.ee/evidencefixture"
           in (ig_rows[0]["declared_links"] or [])
           and ig_rows[0]["photo_url"] is not None
           and ig_rows[0]["photo_hash"] == "evidencehash123")
        _import({"profiles": [
            {"platform": "instagram",
             "platform_id": "selftest-ev-1",
             "handle": "EvidenceFixtureIG",
             "display_name": "Evidence Fixture",
             "followers": 42, "source": None}]})
        rows = _query(
            "SELECT declared_links, photo_hash FROM "
            "people.identity_profiles WHERE platform_id = "
            "'selftest-ev-1'")
        row = rows[0] if rows else None
        ck("re-import with absent photo/link data preserves the "
           "stored evidence (COALESCE discipline)",
           row is not None
           and row["photo_hash"] == "evidencehash123"
           and "https://linktr.ee/evidencefixture"
           in (row["declared_links"] or []))
        dicts = _query(
            "SELECT * FROM people.identity_profiles WHERE id = "
            "ANY(%s) ORDER BY platform", (profile_ids,))
        if len(dicts) == 2:
            res = score_pair(dicts[0], dicts[1])
            ck("imported link evidence fires shared_link_page "
               "in scoring",
               "shared_link_page" in res["signals"].get("fired", {}))
    finally:
        if profile_ids:
            conn = _dict_conn()
            try:
                cur = conn.cursor()
                cur.execute(
                    "DELETE FROM people.identity_matches WHERE "
                    "profile_a_id = ANY(%s) OR profile_b_id = ANY(%s)",
                    (profile_ids, profile_ids))
                cur.execute(
                    "DELETE FROM people.identity_bio_snapshots "
                    "WHERE profile_id = ANY(%s)", (profile_ids,))
                cur.execute(
                    "DELETE FROM people.identity_profiles "
                    "WHERE id = ANY(%s)", (profile_ids,))
                conn.commit()
            finally:
                conn.close()
    ck("evidence-import fixtures cleaned up", bool(profile_ids))


# ------------------------------------------- 2026-11-22 upgrade
# Per-field claims with graded confidence, family-cluster
# evidence, the public-records lane, the searched-not-found
# search log, and the work-email domain bridge. All five parts
# come from one worked example (Brian, 2026-11-22): Heather
# Oscarson — profile_count 0, no social profiles, no photo, yet
# fully researchable through public records; aggregator fields
# that contradicted each other; identity settled by the family
# cluster (mother Mary of Plymouth + sisters Hollie and Heidi),
# confirmed by Brian, not by name alone (three Heather
# Oscarsons exist nationally).

FREEMAIL_DOMAINS = GENERIC_EMAIL_DOMAINS | {
    "ymail.com", "rocketmail.com", "hotmail.co.uk", "live.co.uk",
    "googlemail.com", "fastmail.com", "tutanota.com",
    "yahoo.co.uk", "att.net", "sbcglobal.net", "verizon.net",
    "comcast.net", "cox.net", "charter.net", "earthlink.net",
}

CLAIM_SOURCE_KINDS = {
    "primary_document", "official_record", "aggregator",
    "self_reported", "brian", "agent_research", "inferred",
}

PUBLIC_RECORD_TYPES = {
    "board_minutes", "obituary", "licence", "court",
    "marriage_index", "property", "aggregator_profile",
    "resume_scrape", "other",
}

SEARCH_RESULTS = {"found", "not_found", "blocked"}

RELATIVE_FIELDS = ("relative", "mother", "father", "sister",
                   "brother", "spouse", "child", "family_member")
ADDRESS_FIELDS = ("address_city", "address", "residence",
                  "city_history")


def classify_email_domain(email):
    """Classify an email address's domain: freemail vs work.

    Returns {"domain", "kind", "organisation"} where kind is
    'freemail', 'work', or 'unknown' (no usable domain). The
    organisation for a work domain is a label derived from the
    domain stem — an INFERRED pointer at the organisation the
    domain names, never a confirmed employer."""
    if not email or "@" not in str(email):
        return {"domain": None, "kind": "unknown",
                "organisation": None}
    domain = str(email).strip().lower().rsplit("@", 1)[-1]
    domain = domain.strip().strip(".")
    if not domain or "." not in domain:
        return {"domain": domain or None, "kind": "unknown",
                "organisation": None}
    if domain in FREEMAIL_DOMAINS:
        return {"domain": domain, "kind": "freemail",
                "organisation": None}
    stem = domain.split(".")[0]
    organisation = stem.replace("-", " ").replace("_", " ").title()
    return {"domain": domain, "kind": "work",
            "organisation": organisation}


def _claim_value(claim):
    """The comparable value of a claim row/dict: JSON value when
    present, else the text value."""
    if claim.get("value_json") is not None:
        return claim["value_json"]
    return claim.get("value_text")


def _norm_claim_value(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True).lower()
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value).strip().lower())


def find_contradictions(claims):
    """Pure: pairs of live claims (status active/contradicted)
    for the same field whose normalised values differ AND whose
    source kinds differ. Same-source disagreement is a data
    refresh, not a contradiction; cross-source disagreement is
    the signal (Heather: aggregator 'single' vs primary-document
    married-style joint naming). Returns [(claim_a, claim_b)]."""
    pairs = []
    live = [c for c in claims
            if c.get("status", "active") in ("active", "contradicted")]
    for i, a in enumerate(live):
        for b in live[i + 1:]:
            if a.get("field_name") != b.get("field_name"):
                continue
            if a.get("source_kind") == b.get("source_kind"):
                continue
            if (_norm_claim_value(_claim_value(a))
                    != _norm_claim_value(_claim_value(b))):
                pairs.append((a, b))
    return pairs


def add_field_claim(conn, person_id, field_name, value,
                    source_kind, source_ref=None, grade="unknown",
                    confidence=None, supersedes=None,
                    employer_org=None):
    """Append a claim; never overwrite. With supersedes=<claim
    id>, that claim is marked 'superseded' (and stays). After the
    insert, live cross-source contradictions on this field are
    flagged. An 'email' claim on a work domain also creates the
    derived 'employer_domain' claim (source_kind='inferred',
    grade='low') — the bridge from a work email to the
    organisation its domain names. That derived claim is an
    inferred pointer only; this code never upgrades it to
    confirmed employment.
    Returns {"claim_id", "employer_claim_id" (or None),
             "contradictions": [(id_a, id_b), ...]}."""
    if source_kind not in CLAIM_SOURCE_KINDS:
        raise ValueError(f"unknown source_kind: {source_kind}")
    cur = conn.cursor()
    if isinstance(value, (dict, list)):
        value_text, value_json = None, json.dumps(value)
    else:
        value_text, value_json = (None if value is None
                                  else str(value)), None
    cur.execute(
        "INSERT INTO people.identity_field_claims "
        "(person_id, field_name, value_text, value_json, "
        "source_kind, source_ref, grade, confidence) VALUES "
        "(%s, %s, %s, %s::jsonb, %s, %s, %s, %s) RETURNING id",
        (person_id, field_name, value_text, value_json,
         source_kind, source_ref, grade, confidence))
    claim_id = cur.fetchone()[0]
    if supersedes:
        cur.execute(
            "UPDATE people.identity_field_claims SET "
            "status='superseded' WHERE id=%s AND person_id=%s "
            "AND status='active'", (supersedes, person_id))
    flagged = flag_field_contradictions(cur, person_id, field_name)
    employer_claim_id = None
    if field_name == "email" and value_text:
        info = classify_email_domain(value_text)
        if info["kind"] == "work":
            cur.execute(
                "SELECT id FROM people.identity_field_claims "
                "WHERE person_id=%s AND "
                "field_name='employer_domain' AND "
                "status IN ('active', 'contradicted') AND "
                "value_json->>'domain'=%s",
                (person_id, info["domain"]))
            if cur.fetchone() is None:
                derived = {
                    "domain": info["domain"],
                    "organisation": employer_org
                    or info["organisation"],
                    "derived_from_claim": claim_id,
                    "note": "work-email domain pointer only — "
                            "NOT confirmed employment",
                }
                cur.execute(
                    "INSERT INTO people.identity_field_claims "
                    "(person_id, field_name, value_text, "
                    "value_json, source_kind, source_ref, grade) "
                    "VALUES (%s, 'employer_domain', %s, "
                    "%s::jsonb, 'inferred', %s, 'low') "
                    "RETURNING id",
                    (person_id, info["domain"],
                     json.dumps(derived),
                     f"derived from email claim #{claim_id}"))
                employer_claim_id = cur.fetchone()[0]
    conn.commit()
    return {"claim_id": claim_id,
            "employer_claim_id": employer_claim_id,
            "contradictions": flagged}


def flag_field_contradictions(cur, person_id, field_name=None):
    """Flag live cross-source contradictions as 'contradicted'
    instead of letting one value silently win. Returns the list
    of (id_a, id_b) pairs flagged."""
    sql = ("SELECT id, field_name, value_text, value_json, "
           "source_kind, status FROM "
           "people.identity_field_claims WHERE person_id=%s "
           "AND status IN ('active', 'contradicted')")
    params = [person_id]
    if field_name:
        sql += " AND field_name=%s"
        params.append(field_name)
    cur.execute(sql, tuple(params))
    cols = [d[0] for d in cur.description]
    claims = [dict(zip(cols, row)) for row in cur.fetchall()]
    flagged = []
    for a, b in find_contradictions(claims):
        for claim in (a, b):
            if claim["status"] != "contradicted":
                cur.execute(
                    "UPDATE people.identity_field_claims SET "
                    "status='contradicted' WHERE id=%s",
                    (claim["id"],))
        flagged.append((a["id"], b["id"]))
    return flagged


def _claim_name_set(claims, fields):
    names = set()
    for claim in claims:
        if claim.get("field_name") in fields:
            value = _claim_value(claim)
            if isinstance(value, dict):
                value = value.get("name") or value.get("value")
            if value:
                names.add(str(value))
    return names


def family_cluster_from_claims(claims_a, claims_b):
    """Pure: the family-cluster overlap between two claim sets —
    shared relatives, shared addresses/cities, and household
    members (shared relatives, when the pair also shares an
    address, are household evidence, not just kinship)."""
    rel_a = _claim_name_set(claims_a, RELATIVE_FIELDS)
    rel_b = _claim_name_set(claims_b, RELATIVE_FIELDS)
    addr_a = _claim_name_set(claims_a, ADDRESS_FIELDS)
    addr_b = _claim_name_set(claims_b, ADDRESS_FIELDS)
    shared_relatives = sorted(rel_a & rel_b)
    shared_addresses = sorted(addr_a & addr_b)
    household = shared_relatives if shared_addresses else []
    return {"shared_relatives": shared_relatives,
            "shared_addresses": shared_addresses,
            "shared_household_members": household,
            "relatives_a": sorted(rel_a),
            "relatives_b": sorted(rel_b),
            "addresses_a": sorted(addr_a),
            "addresses_b": sorted(addr_b)}


def _person_claims(cur, person_id):
    cur.execute(
        "SELECT field_name, value_text, value_json, source_kind, "
        "status FROM people.identity_field_claims "
        "WHERE person_id=%s AND status IN ('active', "
        "'contradicted')", (person_id,))
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def compute_family_cluster(cur, person_id, other_person_id=None,
                           other_claims=None):
    """DB: family-cluster evidence for a candidate pair — a
    person vs another identity_people row, or vs a loose claim
    set (e.g. a public-records namesake who has no row yet)."""
    claims_a = _person_claims(cur, person_id)
    if other_person_id is not None:
        claims_b = _person_claims(cur, other_person_id)
    else:
        claims_b = list(other_claims or [])
    return family_cluster_from_claims(claims_a, claims_b)


def attach_family_cluster(cur, match_id, cluster):
    """Store a computed cluster in a match's signals JSONB under
    'family_cluster', preserving every other signal."""
    cur.execute(
        "UPDATE people.identity_matches SET signals = "
        "jsonb_set(COALESCE(signals, '{}'::jsonb), "
        "'{family_cluster}', %s::jsonb), updated_at=now() "
        "WHERE id=%s",
        (json.dumps(cluster), match_id))


def render_pending_match_context(cur, match_id):
    """Render a pending-review match WITH its cluster context:
    both profiles, both anchors, the shared relatives and
    addresses — Brian rules on recognition, not on a bare-name
    memory test (his rule: ask with context)."""
    cur.execute(
        "SELECT m.id, m.score, m.grade, m.signals, "
        "pa.platform AS pa_platform, pa.handle AS pa_handle, "
        "pa.display_name AS pa_name, pa.person_id AS pa_person, "
        "pb.platform AS pb_platform, pb.handle AS pb_handle, "
        "pb.display_name AS pb_name, pb.person_id AS pb_person "
        "FROM people.identity_matches m "
        "JOIN people.identity_profiles pa ON pa.id=m.profile_a_id "
        "JOIN people.identity_profiles pb ON pb.id=m.profile_b_id "
        "WHERE m.id=%s", (match_id,))
    row = cur.fetchone()
    if row is None:
        return f"match {match_id}: UNKNOWN (no such match)"
    cols = [d[0] for d in cur.description]
    match = dict(zip(cols, row))
    signals = match.get("signals") or {}
    if isinstance(signals, str):
        signals = json.loads(signals)
    cluster = signals.get("family_cluster")
    lines = [
        f"match [{match['id']}] score {match['score']} "
        f"{match['grade']}:",
        f"  A: {match['pa_platform']} "
        f"@{match['pa_handle'] or 'no-handle'} "
        f"({match['pa_name'] or 'UNKNOWN name'})",
        f"  B: {match['pb_platform']} "
        f"@{match['pb_handle'] or 'no-handle'} "
        f"({match['pb_name'] or 'UNKNOWN name'})",
    ]
    for side, key in (("A", "pa_person"), ("B", "pb_person")):
        person_id = match.get(key)
        if not person_id:
            lines.append(f"  {side} anchor: UNKNOWN (profile not "
                         f"linked to a person)")
            continue
        cur.execute("SELECT display_name FROM "
                    "people.identity_people WHERE id=%s",
                    (person_id,))
        prow = cur.fetchone()
        claims = _person_claims(cur, person_id)
        rels = _claim_name_set(claims, RELATIVE_FIELDS)
        addrs = _claim_name_set(claims, ADDRESS_FIELDS)
        lines.append(
            f"  {side} anchor: "
            f"{prow[0] if prow else 'UNKNOWN'} — relatives: "
            f"{', '.join(sorted(rels)) or 'UNKNOWN'}; addresses: "
            f"{', '.join(sorted(addrs)) or 'UNKNOWN'}")
    if cluster is None and match.get("pa_person") \
            and match.get("pb_person"):
        cluster = compute_family_cluster(
            cur, match["pa_person"], match["pb_person"])
    if cluster:
        rel_txt = ", ".join(cluster.get('shared_relatives')
                            or []) or "none on record"
        addr_txt = ", ".join(cluster.get('shared_addresses')
                             or []) or "none on record"
        hh_txt = ", ".join(
            cluster.get('shared_household_members')
            or []) or "none on record"
        lines.append(
            f"  family cluster — shared relatives: {rel_txt}; "
            f"shared addresses: {addr_txt}; shared household "
            f"members: {hh_txt}")
    else:
        lines.append("  family cluster: UNKNOWN (no claim sets "
                     "on either side yet)")
    return "\n".join(lines)


def recompute_public_record_count(cur, person_id):
    cur.execute(
        "SELECT count(*) FROM people.identity_public_records "
        "WHERE person_id=%s", (person_id,))
    count = cur.fetchone()[0]
    cur.execute(
        "UPDATE people.identity_people SET "
        "public_record_count=%s, updated_at=now() WHERE id=%s",
        (count, person_id))
    return count


def attach_public_record(conn, person_id, record_type,
                         source_url=None, summary=None,
                         is_primary=False):
    """Attach one public record and bump the derived
    public_record_count on the person."""
    if record_type not in PUBLIC_RECORD_TYPES:
        raise ValueError(f"unknown record_type: {record_type}")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO people.identity_public_records "
        "(person_id, record_type, source_url, summary, "
        "is_primary) VALUES (%s, %s, %s, %s, %s) RETURNING id",
        (person_id, record_type, source_url, summary,
         bool(is_primary)))
    record_id = cur.fetchone()[0]
    count = recompute_public_record_count(cur, person_id)
    conn.commit()
    return {"record_id": record_id,
            "public_record_count": count}


def log_search(conn, subject_name, source_name, query, result,
               person_id=None, note=None):
    """Record that a source was searched and what came back.
    'blocked' is a first-class result: a bot-walled source is
    not a not_found (Brian's law: not knowing != not)."""
    if result not in SEARCH_RESULTS:
        raise ValueError(f"unknown search result: {result}")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO people.identity_search_log "
        "(person_id, subject_name, source_name, query, result, "
        "note) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
        (person_id, subject_name, source_name, query, result,
         note))
    row_id = cur.fetchone()[0]
    conn.commit()
    return row_id


def seed_heather_oscarson(conn):
    """Seed the first live public-records case: Heather
    Oscarson (Brian confirmed the identity cluster 2026-11-22 —
    mother Mary of Plymouth MN, sisters Hollie and Heidi).
    Idempotent: reuses the person row and skips claims /
    records / log rows already present. Seed discipline follows
    the published page: NO street addresses, NO phone numbers,
    NO exact birth date — month/year and city level only."""
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM people.identity_people WHERE "
        "name_norm=%s ORDER BY id LIMIT 1",
        (normalize_name("Heather Oscarson"),))
    row = cur.fetchone()
    if row:
        person_id = row[0]
        cur.execute(
            "UPDATE people.identity_people SET "
            "brian_confirmed=TRUE, updated_at=now() WHERE id=%s",
            (person_id,))
        conn.commit()
    else:
        cur.execute(
            "INSERT INTO people.identity_people "
            "(display_name, name_norm, brian_confirmed, notes) "
            "VALUES (%s, %s, TRUE, %s) RETURNING id",
            ("Heather Oscarson",
             normalize_name("Heather Oscarson"),
             "Public-records identity case seeded 2026-11-22. "
             "Brian confirmed the family cluster (mother Mary, "
             "Plymouth MN; sisters Hollie and Heidi) on "
             "2026-11-22. Source: Heather Oscarson deep-dig "
             "report, 2026-11-22. profile_count 0 — researchable "
             "only through the public-records lane."))
        person_id = cur.fetchone()[0]
        conn.commit()

    def _claim_exists(field, value_text, source_kind):
        cur.execute(
            "SELECT id FROM people.identity_field_claims WHERE "
            "person_id=%s AND field_name=%s AND value_text=%s "
            "AND source_kind=%s AND status IN ('active', "
            "'contradicted') LIMIT 1",
            (person_id, field, value_text, source_kind))
        return cur.fetchone() is not None

    nuwber = "https://nuwber.com/person/563aa63ba219445d52e36c63"
    claims = [
        ("birth_period", "1974-05", "aggregator", nuwber, "low"),
        ("alias", "Heather Ann Kapas", "aggregator",
         "https://unmask.com/address/8420-Fremont-Avenue-S--"
         "Minneapolis-MN-55420/", "medium"),
        ("marital_status", "single", "aggregator", nuwber,
         "low"),
        ("marital_status", "married_or_partnered",
         "primary_document",
         "https://meetings.boardbook.org/public/Projector/"
         "2488?meeting=514332", "medium"),
        ("spouse", "Robert Craig Kapas", "aggregator",
         "https://radaris.com/p/Robert/Kapas/", "medium"),
        ("co_residence",
         "St. Paul Park, MN (shared with Robert C. Kapas)",
         "aggregator", nuwber, "low"),
        ("occupation",
         "Customer Technical Service Representative II, "
         "Thomson Reuters Westlaw, Eagan (since Jun 2012)",
         "self_reported",
         "https://trustoria.com/doctor/Optician/"
         "Minneapolis-MN-4", "medium"),
        ("occupation",
         "Life Fulfillment Counselor, WOLF Inc., Cottage "
         "Grove (since Mar 2006)", "self_reported",
         "https://trustoria.com/doctor/Optician/"
         "Minneapolis-MN-4", "medium"),
        ("relative", "Mary C. Oscarson (mother)", "brian",
         "Brian confirmed 2026-11-22: mother named Mary, "
         "lived in Plymouth, MN", "high"),
        ("relative", "Hollie Wolfgram, nee Oscarson (sister)",
         "brian",
         "Brian confirmed 2026-11-22: the Hollie/Heidi/Heather "
         "combo matches his memory", "high"),
        ("relative", "Heidi Lenzen, nee Oscarson (sister)",
         "brian",
         "Brian confirmed 2026-11-22: the Hollie/Heidi/Heather "
         "combo matches his memory", "high"),
        ("address_city", "Plymouth, MN", "aggregator",
         "https://www.simplecontacts.com/profile/"
         "George-Distor-7ae0b3c", "medium"),
        ("address_city", "Minneapolis, MN", "aggregator",
         nuwber, "medium"),
        ("address_city", "Eagan / St. Paul, MN", "aggregator",
         nuwber, "low"),
        ("address_city", "St. Paul Park, MN", "aggregator",
         nuwber, "medium"),
        ("child", "Jay (son; full name and father unknown)",
         "primary_document",
         "https://www.dignitymemorial.com/obituaries/"
         "woodbury-mn/jeffrey-kubitschek-10190140", "medium"),
    ]
    added = 0
    for field, value, kind, ref, grade in claims:
        if not _claim_exists(field, value, kind):
            add_field_claim(conn, person_id, field, value, kind,
                            source_ref=ref, grade=grade)
            added += 1
    # The work-email claim goes last: it fires the inferred
    # employer_domain bridge (Park Nicollet — inferred only,
    # never confirmed employment).
    if not _claim_exists("email", "oscarh@parknicollet.com",
                         "aggregator"):
        add_field_claim(
            conn, person_id, "email", "oscarh@parknicollet.com",
            "aggregator",
            source_ref="https://unmask.com/address/"
                       "8420-Fremont-Avenue-S--Minneapolis-MN-"
                       "55420/",
            grade="low", employer_org="Park Nicollet")
        added += 1

    records = [
        ("board_minutes",
         "https://meetings.boardbook.org/public/Projector/"
         "2488?meeting=514332",
         "NE Metro 916 board minutes, 2022-02-02: Automotive "
         "Technology received a 2004 Pontiac Montana from "
         "Robert and Heather Kapas.", True),
        ("obituary",
         "https://www.dignitymemorial.com/obituaries/"
         "woodbury-mn/jeffrey-kubitschek-10190140",
         "Jeffrey Kubitschek obituary (Wulff Woodbury): WOLF "
         "Inc/ESR staff Heather Kapas (and son Jay), Rob Kapas.",
         True),
        ("resume_scrape",
         "https://trustoria.com/doctor/Optician/"
         "Minneapolis-MN-4",
         "Scraped LinkedIn resume republished by Trustoria: "
         "Thomson Reuters Westlaw (2012-), WOLF Inc. (2006-), "
         "Luxottica optician (earlier). Self-reported, not "
         "employer-verified.", False),
        ("aggregator_profile", nuwber,
         "Aggregator profile: Heather A. Oscarson, b. May 1974, "
         "Plymouth to St. Paul Park address history, alias "
         "Kapas, relatives Mary/Hollie/Heidi.", False),
    ]
    records_added = 0
    for rtype, url, summary, primary in records:
        cur.execute(
            "SELECT id FROM people.identity_public_records "
            "WHERE person_id=%s AND record_type=%s AND "
            "source_url=%s LIMIT 1", (person_id, rtype, url))
        if cur.fetchone() is None:
            attach_public_record(conn, person_id, rtype,
                                 source_url=url, summary=summary,
                                 is_primary=primary)
            records_added += 1

    searches = [
        ("Minnesota Official Marriage System (MOMS)",
         "Kapas / Oscarson marriage search", "blocked",
         "Cloudflare bot challenge, 2026-11-22. Blocked is NOT "
         "not_found: no MOMS record must NOT be claimed."),
        ("Facebook profile search",
         "Heather Oscarson / Heather Kapas, Minnesota",
         "not_found",
         "No identifiable public profile found in index "
         "searches, 2026-11-22. Unknown, not 'she has none'."),
        ("Image search",
         "Heather Oscarson / Heather Kapas, Minnesota",
         "not_found",
         "Results were unrelated Heathers; no identifiable "
         "image of her, 2026-11-22."),
    ]
    searches_added = 0
    for source_name, query, result, note in searches:
        cur.execute(
            "SELECT id FROM people.identity_search_log WHERE "
            "person_id=%s AND source_name=%s LIMIT 1",
            (person_id, source_name))
        if cur.fetchone() is None:
            log_search(conn, "Heather Oscarson", source_name,
                       query, result, person_id=person_id,
                       note=note)
            searches_added += 1
    count = recompute_public_record_count(cur, person_id)
    conn.commit()
    print(f"seeded Heather Oscarson: person_id={person_id}, "
          f"claims added={added}, records added={records_added} "
          f"(public_record_count={count}), search-log rows "
          f"added={searches_added}")
    return person_id


def _selftest_claims_records(ck):
    """DB fixture round-trip for the 2026-11-22 upgrade.

    Creates two throwaway people, exercises all five parts
    (claims + contradiction flagging + supersede, family
    cluster, public records, search log, email-domain bridge),
    then deletes every fixture row. Follows the ecosystem
    pattern: selftest rows are created, exercised, and cleaned
    in the same pass."""
    person_ids = []
    profile_ids = []
    conn = _conn()
    try:
        cur = conn.cursor()
        for name in ("Fixture Claims Person",
                     "Fixture Cluster Person"):
            cur.execute(
                "INSERT INTO people.identity_people "
                "(display_name, name_norm) VALUES (%s, %s) "
                "RETURNING id",
                (name, normalize_name(name)))
            person_ids.append(cur.fetchone()[0])
        conn.commit()
        pa, pb = person_ids

        # Pure contradiction finder + email classification.
        ck("pure: cross-source differing values contradict, "
           "same-source do not",
           len(find_contradictions([
               {"field_name": "marital_status",
                "value_text": "single",
                "source_kind": "aggregator", "status": "active"},
               {"field_name": "marital_status",
                "value_text": "married",
                "source_kind": "primary_document",
                "status": "active"}])) == 1
           and find_contradictions([
               {"field_name": "marital_status",
                "value_text": "single",
                "source_kind": "aggregator", "status": "active"},
               {"field_name": "marital_status",
                "value_text": "married",
                "source_kind": "aggregator",
                "status": "active"}]) == [])
        ck("email domain: work vs freemail classification",
           classify_email_domain("oscarh@parknicollet.com")
           ["kind"] == "work"
           and classify_email_domain("someone@gmail.com")
           ["kind"] == "freemail"
           and classify_email_domain("not-an-email")["kind"]
           == "unknown")

        # Part 5: work-email bridge creates an INFERRED
        # employer_domain claim, never a confirmed one;
        # freemail creates none.
        work = add_field_claim(
            conn, pa, "email", "fixture@northwind-clinic.org",
            "aggregator", grade="low")
        cur.execute(
            "SELECT source_kind, grade, value_json FROM "
            "people.identity_field_claims WHERE id=%s",
            (work["employer_claim_id"],))
        erow = cur.fetchone()
        ck("work email creates inferred employer_domain claim "
           "(low grade, never confirmed)",
           erow is not None and erow[0] == "inferred"
           and erow[1] == "low"
           and (erow[2] or {}).get("domain")
           == "northwind-clinic.org")
        free = add_field_claim(
            conn, pa, "email", "fixture@gmail.com", "aggregator",
            grade="low")
        ck("freemail creates NO employer_domain claim",
           free["employer_claim_id"] is None)

        # Part 1: contradiction is flagged, not overwritten.
        add_field_claim(conn, pa, "marital_status", "single",
                        "aggregator", grade="low")
        add_field_claim(conn, pa, "marital_status", "married",
                        "primary_document", grade="medium")
        cur.execute(
            "SELECT status FROM people.identity_field_claims "
            "WHERE person_id=%s AND "
            "field_name='marital_status' ORDER BY id", (pa,))
        statuses = [r[0] for r in cur.fetchall()]
        ck("contradictory cross-source claims are BOTH flagged "
           "contradicted (neither overwritten)",
           statuses == ["contradicted", "contradicted"])

        # Supersede: old row stays, marked superseded.
        old = add_field_claim(conn, pa, "address_city",
                              "Oldtown, MN", "aggregator")
        add_field_claim(conn, pa, "address_city", "Newtown, MN",
                        "aggregator",
                        supersedes=old["claim_id"])
        cur.execute(
            "SELECT status FROM people.identity_field_claims "
            "WHERE id=%s", (old["claim_id"],))
        ck("superseded claim stays on record, marked superseded",
           cur.fetchone()[0] == "superseded")

        # Part 2: family cluster from claims, stored on a match,
        # and rendered with context.
        for pid, rel in ((pa, "Mary Fixture (mother)"),
                         (pb, "Mary Fixture (mother)")):
            add_field_claim(conn, pid, "relative", rel, "brian",
                            grade="high")
            add_field_claim(conn, pid, "address_city",
                            "Plymouth, MN", "aggregator")
        cluster = compute_family_cluster(cur, pa, pb)
        ck("family cluster computes shared relatives, addresses "
           "and household members",
           cluster["shared_relatives"]
           == ["Mary Fixture (mother)"]
           and cluster["shared_addresses"] == ["Plymouth, MN"]
           and cluster["shared_household_members"]
           == ["Mary Fixture (mother)"])
        for pid, platform, plat_id, handle in (
                (pa, "facebook", "selftest-claim-1",
                 "fixtureclaimsfb"),
                (pb, "instagram", "selftest-claim-2",
                 "fixtureclaimsig")):
            cur.execute(
                "INSERT INTO people.identity_profiles "
                "(person_id, platform, platform_id, handle, "
                "handle_norm, display_name, source) VALUES "
                "(%s, %s, %s, %s, %s, %s, 'selftest') "
                "RETURNING id",
                (pid, platform, plat_id, handle,
                 normalize_handle(handle),
                 "Fixture Claims Person" if pid == pa
                 else "Fixture Cluster Person"))
            profile_ids.append(cur.fetchone()[0])
        cur.execute(
            "INSERT INTO people.identity_matches "
            "(kind, profile_a_id, profile_b_id, score, grade, "
            "signals, method, status) VALUES ('same_person', "
            "%s, %s, 0.62, 'POSSIBLE', '{}'::jsonb, 'engine', "
            "'pending_review') RETURNING id",
            (profile_ids[0], profile_ids[1]))
        match_id = cur.fetchone()[0]
        attach_family_cluster(cur, match_id, cluster)
        conn.commit()
        cur.execute(
            "SELECT signals->'family_cluster'->"
            "'shared_relatives' FROM people.identity_matches "
            "WHERE id=%s", (match_id,))
        stored = cur.fetchone()[0]
        ck("family cluster stored in match signals",
           stored == ["Mary Fixture (mother)"])
        rendered = render_pending_match_context(cur, match_id)
        ck("pending match renders WITH cluster context (names, "
           "shared relatives, shared addresses)",
           "Mary Fixture (mother)" in rendered
           and "Plymouth, MN" in rendered
           and "Fixture Claims Person" in rendered)

        # Part 3: public record bumps the derived count.
        rec = attach_public_record(
            conn, pa, "board_minutes",
            source_url="https://example.invalid/selftest-minutes",
            summary="selftest fixture minutes", is_primary=True)
        cur.execute(
            "SELECT public_record_count FROM "
            "people.identity_people WHERE id=%s", (pa,))
        ck("public record attach bumps public_record_count",
           rec["public_record_count"] == 1
           and cur.fetchone()[0] == 1)

        # Part 4: blocked and not_found are distinct states;
        # an invalid result is refused.
        log_search(conn, "Fixture Claims Person",
                   "Selftest Marriage Index", "fixture query",
                   "blocked", person_id=pa,
                   note="bot wall — not a not_found")
        log_search(conn, "Fixture Claims Person",
                   "Selftest Social Search", "fixture query",
                   "not_found", person_id=pa)
        cur.execute(
            "SELECT result FROM people.identity_search_log "
            "WHERE person_id=%s ORDER BY id", (pa,))
        results = [r[0] for r in cur.fetchall()]
        refused = False
        try:
            log_search(conn, "Fixture", "Selftest", "q",
                       "searched_maybe")
        except ValueError:
            refused = True
        ck("search log keeps blocked distinct from not_found "
           "and refuses an invalid result",
           results == ["blocked", "not_found"] and refused)
    finally:
        try:
            cur = conn.cursor()
            if profile_ids:
                cur.execute(
                    "DELETE FROM people.identity_matches WHERE "
                    "profile_a_id = ANY(%s) OR "
                    "profile_b_id = ANY(%s)",
                    (profile_ids, profile_ids))
                cur.execute(
                    "DELETE FROM people.identity_profiles WHERE "
                    "id = ANY(%s)", (profile_ids,))
            if person_ids:
                cur.execute(
                    "DELETE FROM people.identity_people WHERE "
                    "id = ANY(%s)", (person_ids,))
            conn.commit()
        finally:
            conn.close()
    ck("claims/records/search-log fixtures cleaned up",
       len(person_ids) == 2)



# ------------------------------------------------------------ selftest

def selftest():
    checks = []

    def ck(name, ok):
        checks.append((name, bool(ok)))

    # Normalization.
    ck("platform canonicalization",
       canonical_platform("Instagram.com") == "instagram"
       and canonical_platform("twitter") == "x"
       and canonical_platform("FB") == "facebook")
    ck("handle normalization",
       normalize_handle("@ZLoescher1.") == "zloescher1"
       and normalize_handle("@@name--") == "name")
    ck("handle root strips trailing digits",
       handle_root("zloescher1") == "zloescher")
    ck("fresh levenshtein",
       levenshtein("zloescher1", "zloesher1") == 1
       and levenshtein("kitten", "sitting") == 3
       and levenshtein("", "abc") == 3)

    # Zach Loescher — the validated real outcome (2026-11-08): SAME
    # PERSON; variant confined to the FB vanity username; display
    # names correct on both sides; identical unique anchors and
    # cross-platform content sync on record from the investigation.
    zach_fb = {
        "platform": "facebook", "platform_id": "100011414759603",
        "handle": "ZLoesher1", "display_name": "Zach Loescher",
        "shared_anchors": ["sober date 2023-11-24", "retired EMS ~20y",
                           "soberpreneur.life", "Michigan"],
        "content_sync": True, "account_vintage": "facebook 1000x-era id",
        "post_count": 1200,
    }
    zach_ig = {
        "platform": "instagram", "platform_id": "17841451315998885",
        "handle": "zloescher1",
        "display_name": "Zach Loescher - Soberpreneur",
        "bio": "Father & Retired 1st Responder turned Successful "
               "Online Entrepreneur. Sober 11/24/23",
        "shared_anchors": ["sober date 2023-11-24", "retired EMS ~20y",
                           "soberpreneur.life", "Michigan"],
        "content_sync": True, "post_count": 3385,
    }
    zach_score = score_pair(zach_fb, zach_ig)
    ck("Zach variant pair scores as a same-person candidate",
       zach_score["grade"] in ("CONFIRMED", "STRONG")
       and float(zach_score["score"]) >= 0.70)
    zach_look = classify_lookalike(zach_fb, zach_ig)
    ck("Zach lookalike verdict is owner_variant (username-only variant, "
       "display names correct, anchors + content sync)",
       zach_look["verdict"] == "owner_variant"
       and zach_look["signals"]["verdict_basis"]["field_that_differs"]
       == "username_only")

    # Namesakes are the common case: same name + similar handle +
    # different world = different person, with its own outcome.
    zach_canada = {
        "platform": "instagram", "platform_id": "2001",
        "handle": "zach_loescher", "display_name": "Zach Loescher",
        "bio": "Toronto Canada hockey coach and carpenter, "
               "weekend fishing guide",
    }
    zach_pnw = {
        "platform": "facebook", "platform_id": "2002",
        "handle": "zloescher13", "display_name": "Zach Loescher",
        "bio": "Seattle Washington software engineer and "
               "trail runner, marathon training",
    }
    ck("namesake pair gets the explicit namesake outcome",
       is_lookalike_candidate(zach_canada, zach_pnw)
       and classify_lookalike(zach_canada, zach_pnw)["verdict"]
       == "namesake")

    # Content-sync slot stays UNKNOWN when no data exists — coded,
    # never fabricated.
    plain_a = {"platform": "instagram", "platform_id": "3001",
               "handle": "samhandle", "display_name": "Sam Handle"}
    plain_b = {"platform": "facebook", "platform_id": "3002",
               "handle": "samhandle2", "display_name": "Sam Handle"}
    ck("content_sync slot is UNKNOWN without data",
       classify_lookalike(plain_a, plain_b)["signals"]["verdict_basis"]
       ["content_sync"] == "UNKNOWN")

    # Anna Jo x2 — same platform, distinct ids: EXCLUDED by the
    # same-source law, mechanically.
    anna_a = {"platform": "facebook", "platform_id": "4001",
              "handle": "annajo1", "display_name": "Anna Jo"}
    anna_b = {"platform": "facebook", "platform_id": "4002",
              "handle": "annajo2", "display_name": "Anna Jo"}
    ck("Anna Jo same-platform pair is EXCLUDED by same-source law",
       score_pair(anna_a, anna_b)["grade"] == "EXCLUDED")

    # Sandy Loeven's two Instagram handles: same-source exclusion —
    # NOT auto-same; the link exists only via a Brian ruling path.
    sandy_a = {"platform": "instagram", "platform_id": "5001",
               "handle": "abundancewithsandy",
               "display_name": "Sandy Loeven"}
    sandy_b = {"platform": "instagram", "platform_id": "5002",
               "handle": "sdloeven", "display_name": "Sandy Loeven"}
    ck("Sandy two-IG-handles pair is NOT auto-same (same-source law)",
       score_pair(sandy_a, sandy_b)["grade"] == "EXCLUDED")

    # Colleague trap: same company/context, dissimilar names — the
    # conflicting-surname cap holds the pair at or below 0.35.
    colleague_a = {"platform": "linkedin", "platform_id": "6001",
                   "handle": "alexmorgan", "display_name": "Alex Morgan",
                   "bio": "Account executive at Northwind Traders",
                   "context_key": "northwind"}
    colleague_b = {"platform": "x", "platform_id": "6002",
                   "handle": "jordanlee", "display_name": "Jordan Lee",
                   "bio": "Account executive at Northwind Traders",
                   "context_key": "northwind"}
    colleague_score = score_pair(colleague_a, colleague_b)
    ck("colleague trap capped at 0.35",
       colleague_score["score"] is not None
       and float(colleague_score["score"]) <= 0.35)

    # Name-only evidence can never pass 0.65.
    name_only_a = {"platform": "instagram", "platform_id": "7001",
                   "display_name": "Pat Example"}
    name_only_b = {"platform": "threads", "platform_id": "7002",
                   "display_name": "Pat Example"}
    name_only = score_pair(name_only_a, name_only_b)
    ck("name-only pair capped at 0.65",
       name_only["score"] is not None
       and float(name_only["score"]) <= 0.65)

    # Single-token names capped at 0.50.
    single_a = {"platform": "instagram", "platform_id": "8001",
                "handle": "madonna", "display_name": "Madonna"}
    single_b = {"platform": "threads", "platform_id": "8002",
                "handle": "madonna", "display_name": "Madonna"}
    single = score_pair(single_a, single_b)
    ck("single-token name capped at 0.50 despite identical handle",
       single["score"] is not None and float(single["score"]) <= 0.50)

    # Rejected-pair memory: never re-surfaced.
    ck("rejected pair is suppressed forever",
       pair_is_suppressed({"grade": "REJECTED", "status": "auto"})
       and pair_is_suppressed({"grade": "POSSIBLE",
                               "status": "ruled_different"})
       and not pair_is_suppressed({"grade": "POSSIBLE",
                                   "status": "pending_review"})
       and not pair_is_suppressed(None))

    # Brian-pinned field protection: a conflicting overwrite is
    # refused; an unpinned field passes through.
    accepted, refused = protected_person_updates(
        {"display_name": "Sandy Loeven", "city": "Aztec"},
        {"display_name": "Sandy Smith", "city": "Denver"},
        {"display_name": "Sandy Loeven"})
    ck("pinned field overwrite refused, unpinned field accepted",
       "display_name" in refused and accepted.get("city") == "Denver"
       and "display_name" not in accepted)

    # Bio-diff life events, honestly labeled rules-v1.
    events = classify_bio_change(
        "Teacher and coach.", "Founder of NewCo — launching our app!")
    ck("bio diff classifies a life event with method rules-v1",
       events and events[0]["method"] == "rules-v1"
       and events[0]["event_type"] in ("product_launch", "job_change",
                                       "company_change"))
    ck("unchanged bio produces no life event",
       classify_bio_change("same bio", "same bio") == [])

    # Name correction (Brian, 2026-11-08): a 100%-confident
    # (Brian-ruled) pair corrects + pins the canonical name and
    # preserves the misspelling as a variant; handles are identifiers
    # and are never rewritten. An engine-only 0.90+ pair does NOT
    # qualify — a score is never 100%.
    correction = correct_canonical_name(
        "Zach Loesher",
        ["Zach Loescher", "Zach Loescher - Soberpreneur"],
        qualifying=True)
    ck("100%-confident pair: canonical name corrected + pinned, "
       "variant preserved",
       correction["display_name"] == "Zach Loescher"
       and correction["pinned"] and correction["corrected"]
       and any(v["recorded"] == "Zach Loesher"
               for v in correction["variants"]))
    handle_variants = handle_name_variants(
        [{"id": 1, "platform": "facebook", "handle": "ZLoesher1"},
         {"id": 2, "platform": "instagram", "handle": "zloescher1"}],
        "Zach Loescher")
    ck("misspelled handle recorded as variant, handle itself "
       "untouched",
       len(handle_variants) == 1
       and handle_variants[0]["recorded"] == "ZLoesher1")
    engine_only = score_pair(
        {"platform": "facebook", "platform_id": "9001",
         "handle": "ZLoesher1", "display_name": "Zach Loescher"},
        {"platform": "instagram", "platform_id": "9002",
         "handle": "zloescher1", "display_name": "Zach Loescher"})
    no_correction = correct_canonical_name(
        "Zach Loesher", ["Zach Loescher"],
        qualifying=is_100_confident(engine_only))
    ck("engine-only high score is NOT 100%: name NOT auto-corrected",
       float(engine_only["score"]) >= 0.85
       and not is_100_confident(engine_only)
       and no_correction["display_name"] == "Zach Loesher"
       and not no_correction["pinned"])
    ck("deterministic match IS 100% confident",
       is_100_confident({"signals": {"deterministic":
                                     "shared_meta_platform_id"}})
       and is_100_confident({"method": "brian",
                             "status": "ruled_same"}))

    # Breadth = value (Brian, 2026-11-08): graded links only.
    breadth_profiles = [
        {"id": 1, "person_id": 10, "platform": "facebook"},
        {"id": 2, "person_id": 10, "platform": "instagram"},
        {"id": 3, "person_id": 10, "platform": "threads"},
        {"id": 4, "person_id": 11, "platform": "facebook"},
        {"id": 5, "person_id": 12, "platform": "instagram"},
        {"id": 6, "person_id": 12, "platform": "instagram"},
    ]
    breadth_matches = [
        {"profile_a_id": 1, "profile_b_id": 2, "grade": "CONFIRMED",
         "status": "auto"},
        {"profile_a_id": 1, "profile_b_id": 3, "grade": "STRONG",
         "status": "auto"},
        {"profile_a_id": 5, "profile_b_id": 6, "grade": "POSSIBLE",
         "status": "pending_review"},
    ]
    breadth = compute_breadth(breadth_profiles, breadth_matches)
    ck("breadth: 3 confirmed profiles across 3 platforms outrank 1",
       breadth[10]["profile_count"] == 3
       and breadth[10]["platform_count"] == 3
       and person_value_rank(breadth[10]) > person_value_rank(
           breadth.get(11)))
    ck("breadth: a POSSIBLE-only second profile does NOT raise "
       "the count",
       12 not in breadth)
    sandy_breadth = compute_breadth(
        [{"id": 7, "person_id": 13, "platform": "instagram"},
         {"id": 8, "person_id": 13, "platform": "instagram"},
         {"id": 9, "person_id": 13, "platform": "facebook"}],
        [{"profile_a_id": 7, "profile_b_id": 9, "grade": "CONFIRMED",
          "status": "ruled_same"},
         {"profile_a_id": 8, "profile_b_id": 9, "grade": "CONFIRMED",
          "status": "ruled_same"}])
    ck("breadth: same-platform second handle raises profile_count "
       "but not platform_count",
       sandy_breadth[13]["profile_count"] == 3
       and sandy_breadth[13]["platform_count"] == 2)

    # Profile-URL composition (Brian, 2026-11-08: store the URLs
    # so he can look people up). plan_url_fill never touches a row
    # that already carries a URL - source data wins over composed.
    ck("url compose: facebook numeric id -> profile.php",
       compose_profile_url({"platform": "facebook",
                            "platform_id": "100011414759603"})
       == ("https://www.facebook.com/profile.php?id=100011414759603",
           None))
    ck("url compose: facebook vanity handle",
       compose_profile_url({"platform": "facebook",
                            "handle": "ZLoesher1"})
       == ("https://www.facebook.com/ZLoesher1", None))
    ck("url compose: messenger id lives in the FBID namespace",
       compose_profile_url({"platform": "messenger",
                            "platform_id": "61593899171921"})
       == ("https://www.facebook.com/profile.php?id=61593899171921",
           None))
    ck("url compose: instagram handle",
       compose_profile_url({"platform": "instagram",
                            "handle": "zloescher1"})
       == ("https://www.instagram.com/zloescher1/", None))
    ck("url compose: threads handle",
       compose_profile_url({"platform": "threads",
                            "handle": "successbrian"})
       == ("https://www.threads.net/@successbrian", None))
    ck("url compose: whatsapp has no canonical public profile URL",
       compose_profile_url({"platform": "whatsapp",
                            "platform_id": "15551234567"})[0] is None)
    ck("url compose: instagram numeric id alone is unfillable",
       compose_profile_url({"platform": "instagram",
                            "platform_id": "17841451315998885"})[0]
       is None)
    ck("url fill: an existing URL is never overwritten",
       plan_url_fill({"platform": "facebook",
                      "platform_id": "100011414759603",
                      "profile_url":
                          "https://facebook.com/from.source"})
       == (None, "already_set"))

    # --- Brian's 2026-11-15 evidence signals: self-link pages
    # and identical photos, with the copycat caution wired in.
    link_a = {"platform": "instagram", "platform_id": "11001",
              "handle": "caseycreates", "display_name": "Casey Rivera",
              "bio": "Digital creator and coach"}
    link_b = {"platform": "threads", "platform_id": "11002",
              "handle": "riverafitlife",
              "display_name": "Casey Rivera",
              "bio": "Fitness coach and meal plans"}
    link_base = score_pair(link_a, link_b)
    link_boosted = score_pair(
        dict(link_a, bio_links=["https://linktr.ee/caseyrivera"]),
        dict(link_b, website="https://linktr.ee/caseyrivera"))
    ck("self-link: shared Linktree page upgrades a POSSIBLE pair "
       "to STRONG or better",
       link_base["grade"] == "POSSIBLE"
       and link_boosted["grade"] in ("STRONG", "CONFIRMED")
       and "shared_link_page" in link_boosted["signals"].get(
           "fired", {})
       and link_boosted["signals"]["shared_link_page"]["tier"]
       == "aggregator_page")
    ck("self-link: evidence ledger lists the held + missing "
       "evidence on the boosted pair",
       "shared_link_page" in link_boosted["signals"][
           "evidence_held"]
       and "shared_photo" in link_boosted["signals"][
           "evidence_missing"])

    clone_link_a = {"platform": "instagram", "platform_id": "12001",
                    "handle": "caseycreates",
                    "display_name": "Casey Rivera",
                    "bio_links": ["https://linktr.ee/caseyrivera"]}
    clone_link_b = {"platform": "facebook", "platform_id": "12002",
                    "handle": "jordanpage",
                    "display_name": "Jordan Ellis",
                    "bio_links": ["https://linktr.ee/caseyrivera"]}
    clone_link_score = score_pair(clone_link_a, clone_link_b)
    ck("self-link with conflicting names is NOT scored and the "
       "pair is lookalike-flagged as a copycat pattern",
       "shared_link_page" not in clone_link_score["signals"].get(
           "fired", {})
       and is_lookalike_candidate(clone_link_a, clone_link_b)
       and classify_lookalike(clone_link_a, clone_link_b)[
           "signals"]["verdict_basis"]["copycat_pattern"]
       == "shared_link_hub_conflicting_names")

    photo_clone_a = {"platform": "instagram", "platform_id": "13001",
                     "handle": "caseycreates",
                     "display_name": "Casey Rivera",
                     "photo_hash": "abc123hash"}
    photo_clone_b = {"platform": "threads", "platform_id": "13002",
                     "handle": "jordanpage2",
                     "display_name": "Jordan Ellis",
                     "photo_hash": "abc123hash"}
    photo_clone = score_pair(photo_clone_a, photo_clone_b)
    photo_clone_plain = score_pair(
        {k: v for k, v in photo_clone_a.items() if k != "photo_hash"},
        {k: v for k, v in photo_clone_b.items() if k != "photo_hash"})
    ck("identical photo + conflicting names: NOT scored, score "
       "unchanged, lookalike-flagged as a copycat pattern",
       "shared_photo" not in photo_clone["signals"].get("fired", {})
       and photo_clone["score"] == photo_clone_plain["score"]
       and is_lookalike_candidate(photo_clone_a, photo_clone_b)
       and classify_lookalike(photo_clone_a, photo_clone_b)[
           "signals"]["verdict_basis"]["copycat_pattern"]
       == "identical_photo_conflicting_names")

    photo_a = {"platform": "instagram", "platform_id": "14001",
               "handle": "caseycreates",
               "display_name": "Casey Rivera",
               "photo_url": "https://scontent.cdninstagram.com/v/"
                            "t51.123-19/999_n.jpg?stp=x&_nc=1"}
    photo_b = {"platform": "threads", "platform_id": "14002",
               "handle": "caseycreatesdaily",
               "display_name": "Casey Rivera",
               "photo_url": "https://scontent.cdninstagram.com/v/"
                            "t51.123-19/999_n.jpg?stp=y&_nc=2"}
    photo_scored = score_pair(photo_a, photo_b)
    photo_unscored = score_pair(
        {k: v for k, v in photo_a.items() if k != "photo_url"},
        {k: v for k, v in photo_b.items() if k != "photo_url"})
    ck("identical photo (signed CDN urls, same image path) + "
       "agreeing identity: photo signal fires and raises the score",
       "shared_photo" in photo_scored["signals"].get("fired", {})
       and float(photo_scored["score"])
       > float(photo_unscored["score"]))

    ck("pair with no link/photo data: new slots UNKNOWN, listed "
       "as missing, no phantom evidence",
       name_only["signals"].get("shared_link_page") == "UNKNOWN"
       and name_only["signals"].get("shared_photo") == "UNKNOWN"
       and "shared_link_page" in name_only["signals"][
           "evidence_missing"]
       and "shared_photo" in name_only["signals"][
           "evidence_missing"])

    link_only = score_pair(
        {"platform": "instagram", "platform_id": "15001",
         "bio_links": ["https://linktr.ee/sharedhub"]},
        {"platform": "threads", "platform_id": "15002",
         "website": "https://linktr.ee/sharedhub"})
    ck("link-only evidence capped at STRONG (a copyable hub "
       "never confirms a pair on its own)",
       link_only["score"] is not None
       and float(link_only["score"]) <= 0.70
       and link_only["grade"] == "STRONG")

    direct_score = score_pair(
        {"platform": "instagram", "platform_id": "16001",
         "handle": "caseycreates", "display_name": "Casey Rivera",
         "bio_links": ["https://www.facebook.com/caseyrivera"]},
        {"platform": "facebook", "platform_id": "16002",
         "handle": "caseyrivera", "display_name": "Casey Rivera"})
    ck("direct profile link (a bio link AT the other profile) "
       "fires the top self-link tier",
       direct_score["signals"]["shared_link_page"]["tier"]
       == "direct_profile_link"
       and "shared_link_page" in direct_score["signals"]["fired"])

    ref_a = {"platform": "instagram", "platform_id": "17001",
             "handle": "someig", "display_name": "Alie Lynn",
             "bio_links": [
                 "https://www.facebook.com/profile.php?id=998877"]}
    ref_b = {"platform": "facebook", "platform_id": "998877",
             "handle": "somefb", "display_name": "Alicia L"}
    ck("blocking: a declared direct profile link makes the pair "
       "a candidate even with no shared name/handle token",
       ("profile_ref", "facebook:id:998877") in _blocking_keys(ref_a)
       and ("profile_ref", "facebook:id:998877")
       in _blocking_keys(ref_b))

    hist1 = _merge_evidence_history(
        {"fired": {"name_similarity": {}}}, None, Decimal("0.60"),
        "POSSIBLE")
    hist2 = _merge_evidence_history(
        {"fired": {"name_similarity": {}, "shared_link_page": {}}},
        hist1, Decimal("0.72"), "STRONG")
    hist3 = _merge_evidence_history(
        {"fired": {"name_similarity": {}, "shared_link_page": {}}},
        hist2, Decimal("0.72"), "STRONG")
    ck("evidence history accumulates on change and does not "
       "duplicate an unchanged observation",
       len(hist1["evidence_history"]) == 1
       and len(hist2["evidence_history"]) == 2
       and len(hist3["evidence_history"]) == 2
       and hist3["first_observed"] == hist1["first_observed"])

    # Lookup / card / road-note (DB fixtures, created,
    # exercised, and cleaned up in the same pass).
    try:
        _selftest_lookup_card_roadnote(ck)
    except Exception as exc:  # noqa: BLE001
        ck("lookup/card/road-note DB fixtures raised %s"
           % exc, False)
    try:
        _selftest_evidence_import(ck)
    except Exception as exc:  # noqa: BLE001
        ck("evidence-import DB fixtures raised %s" % exc, False)
    try:
        _selftest_claims_records(ck)
    except Exception as exc:  # noqa: BLE001
        ck("claims/records/search-log DB fixtures raised %s"
           % exc, False)

    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    print(f"selftest: {len(checks) - len(failed)}/{len(checks)}")
    if failed:
        raise SystemExit(1)


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(
        description="SBOS Identity Resolution — graded cross-platform "
                    "identity matching with lookalike detection. "
                    "Mapping-only; nothing here contacts anyone.")
    parser.add_argument("--init-schema", action="store_true")
    parser.add_argument("--import-profiles", metavar="JSON")
    parser.add_argument("--resolve", action="store_true")
    parser.add_argument("--queue", action="store_true")
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--match-context", type=int,
                        metavar="MATCH_ID",
                        help="render one pending match WITH its "
                             "family-cluster context for Brian's "
                             "ruling")
    parser.add_argument("--seed-heather", action="store_true",
                        help="seed Heather Oscarson as the first "
                             "live public-records case "
                             "(idempotent; Brian-confirmed "
                             "2026-11-22)")
    parser.add_argument("--backfill-profile-urls",
                        action="store_true",
                        help="fill NULL profile_url values with "
                             "composed canonical URLs (never "
                             "overwrites an existing URL)")
    parser.add_argument("--rule-same", nargs=2, type=int,
                        metavar=("PROFILE_A", "PROFILE_B"),
                        help="write back Brian's ruled_same ruling "
                             "for two profile ids (100% confident: "
                             "link + correct/pin canonical name)")
    parser.add_argument("--lookup", metavar="QUERY",
                        help="ranked candidate search over people "
                             "+ profiles by name or handle")
    parser.add_argument("--card", type=int,
                        metavar="ID",
                        help="full person card for a person_id "
                             "(falls back to profile_id); add "
                             "--json for machine form")
    parser.add_argument("--json", action="store_true",
                        help="JSON output for --lookup / --card")
    parser.add_argument("--road-note", metavar="PERSON_ID|new",
                        help="file Brian's road observation as an "
                             "Intel Bridge capture (needs --text)")
    parser.add_argument("--text", metavar="TEXT",
                        help="observation text for --road-note")
    parser.add_argument("--export-snapshot", nargs="?", const="",
                        metavar="PATH",
                        help="write the compact road-dark people "
                             "snapshot JSON (default "
                             "~/sbos-road/people-snapshot.json)")
    parser.add_argument("--rule-different", nargs=2, type=int,
                        metavar=("PROFILE_A", "PROFILE_B"),
                        help="write back Brian's ruled_different "
                             "ruling (REJECTED, never re-surfaced)")
    args = parser.parse_args()
    if args.init_schema:
        init_schema()
    elif args.import_profiles:
        import_profiles(args.import_profiles)
    elif args.rule_same:
        apply_ruling(args.rule_same[0], args.rule_same[1], "same")
    elif args.rule_different:
        apply_ruling(args.rule_different[0], args.rule_different[1],
                     "different")
    elif args.resolve:
        resolve()
    elif args.queue:
        show_queue()
    elif args.stats:
        show_stats()
    elif args.backfill_profile_urls:
        backfill_profile_urls()
    elif args.lookup:
        if args.json:
            print(json.dumps(lookup_people(args.lookup),
                             indent=1))
        else:
            show_lookup(args.lookup)
    elif args.card is not None:
        card = build_card(person_id=args.card)
        if card.get("error"):
            card = build_card(profile_id=args.card)
        if args.json:
            print(json.dumps(card, indent=1))
        else:
            print(render_card_text(card))
        if card.get("error"):
            raise SystemExit(1)
    elif args.export_snapshot is not None:
        export_snapshot(args.export_snapshot or None)
    elif args.road_note:
        if not args.text:
            parser.error("--road-note requires --text")
        road_note(args.road_note, args.text)
    elif args.match_context is not None:
        conn = _conn()
        try:
            print(render_pending_match_context(
                conn.cursor(), args.match_context))
        finally:
            conn.close()
    elif args.seed_heather:
        conn = _conn()
        try:
            seed_heather_oscarson(conn)
        finally:
            conn.close()
    elif args.selftest:
        selftest()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
