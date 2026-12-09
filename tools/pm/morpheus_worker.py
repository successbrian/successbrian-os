#!/usr/bin/env python3
"""Morpheus judgment worker — the decomposition ruling, built.

Brian (2026-10-24): Altair, Meghan, and Lyra break work down so that
Morpheus can run a lot of things. This worker is the executing half of
that ruling. It claims PM steps of kind 'judgment' and runs each one as
ONE small, constrained Morpheus call:

  payload = {"instruction": "...", "context": "...",
             "output_keys": ["angle", "confidence"], "max_tokens": 800}

Rules enforced in code, not in prompts:
  * PACKET SIZE: instruction + context over MAX_PACKET_CHARS is refused
    ('packet too large — needs breakdown'). Oversized work goes back to
    the council to be split, never stuffed into the model.
  * OUTPUT CONTRACT: the reply must contain a JSON object holding every
    named output key. The prompt names those keys; a reply that misses
    gets deterministic salvage, then ONE re-ask naming the defect —
    the worker never guesses or patches a verdict itself, and output
    still unsound after the re-ask FAILS the step.
  * QUIET WINDOW: no model calls 02:00-05:00 (board window doctrine).
  * CONNECTION DISCIPLINE: no database connection is ever held open
    across a model call. This fleet's PG connections die when held
    idle across long calls ('SSL connection has been closed
    unexpectedly' — learned live twice on 2026-10-24). Fetch, close,
    call, then finish on a fresh connection.

A finished judgment step stores {parsed, raw_tail, usage, duration_s,
attempts} as its result (cost recorded 2026-12-08 — before that the
price of a judgment, and of its failures, was measured nowhere).

2026-12-08 fix stack (pm-failure dig, second_brain 109910; Brian's
order "do those fixes"):
  * the prompt NAMES the output keys it enforces (Fix 1 — the
    deep_split pinning pattern of 2026-10-28, finally ported here);
  * deterministic salvage first, then ONE repair re-ask naming the
    defect and the exact keys (Fix 3); camelCase conditions dialect
    accepted by the normalizer (Fix 3a);
  * a call timeout gets ONE retry, cause-coded (Fix 4);
  * machinery-class failures pulse clerk_checkins (Fix 6) and carry
    a cause code; the malformed-payload class is permanent.

2026-12-09 judge hardening (Brian's order "build them"; research
row 109911 items 3/4/5, remainder after the 2026-12-08 stack):
  * the verdict is a named ENUM — pass / fail / unknown — validated
    at the 'verdict' key: a string outside the known word sets is
    unrecognized (repair re-ask), never silently read as a fail;
  * 'unknown' is the insufficient-evidence escape: valid only WITH
    evidence, it completes the step as a judged outcome (recorded
    as outcome='unknown'), never a machinery failure;
  * the prompt orders evidence BEFORE verdict and names the enum;
  * two more salvage dialects from the failure record: the
    single-key criterion verdict ({"Gap G4": "FAIL"} — 23 failed
    steps) and the suffixed status key ({"report_status": "PASS"});
  * packet_too_large joins the machinery causes as a permanent
    class (same payload, same failure — the repair step is the
    remedy, via breakdown).
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pm_core  # noqa: E402

ENDPOINT = "http://127.0.0.1:11437/v1/chat/completions"
MODEL = "morpheus"
MAX_PACKET_CHARS = 24000  # ~6k tokens: one question, one small packet
ACTOR = "morpheus-worker"


def in_quiet_window(now=None):
    h = (now or datetime.now()).hour
    return 2 <= h < 5


def _ordered_keys(keys):
    """Evidence before verdict (2026-12-09, judge schema
    hardening): the contract lists evidence first and the verdict
    last, so the judge writes its grounds before its conclusion —
    the ordering the LLM-as-judge practice prescribes (research row
    109911 item 5) and the house default now follows. Contracts
    without a verdict keep their authored order."""
    if not keys or "verdict" not in keys:
        return list(keys or [])
    head = ["evidence"] if "evidence" in keys else []
    mid = [k for k in keys if k not in ("evidence", "verdict")]
    return head + mid + ["verdict"]


def build_prompt(instruction, context, output_keys=None):
    """The prompt names the contract the gate enforces (Fix 1,
    2026-12-08). Until tonight the worker demanded output_keys of
    the reply but never named them in the prompt — the missing-keys
    failure class was manufactured in that gap. deep_split.py has
    pinned the exact keys in its instructions since 2026-10-28
    (measured: retries then passed first try); this is that pattern
    applied at the worker, so every judgment creator benefits.
    Since 2026-12-09 the named keys are ordered evidence-first /
    verdict-last, and a verdict contract also carries the enum
    guidance: one criterion, evidence first, verdict one of
    pass / fail / unknown, unknown only with its evidence."""
    keys = _ordered_keys(output_keys)
    if keys:
        contract = ("Reply with a single JSON object containing exactly "
                    f"these output keys: {', '.join(keys)} — "
                    "no prose, no markdown fences.")
        if "verdict" in keys:
            contract += (
                " Judge only the single criterion in the instruction. "
                "Write the evidence first and the verdict last; the "
                "verdict must be one of pass, fail, unknown — use "
                "unknown, with the evidence for why, when the "
                "material is insufficient to judge.")
    else:
        contract = ("Reply with a single JSON object only — no prose, "
                    "no markdown fences.")
    return f"{instruction}\n\nCONTEXT:\n{context}\n\n{contract}"


def _raw_call(prompt, max_tokens):
    """One Morpheus call. Returns (content, usage, duration_s)."""
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }).encode()
    req = urllib.request.Request(ENDPOINT, data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=900) as r:
        data = json.loads(r.read().decode())
    return (data["choices"][0]["message"]["content"],
            data.get("usage") or {}, round(time.time() - t0, 2))


def call_morpheus(instruction, context, max_tokens, output_keys=None):
    return _raw_call(build_prompt(instruction, context, output_keys),
                     max_tokens)


def extract_json(text):
    if not text:
        return None
    # Salvage order (Fix 3a, 2026-12-08): the reply as-is, then with
    # markdown fences stripped — deterministic, free, before any
    # model re-ask is spent.
    for cand in (text, re.sub(r"```(?:json)?", "", text)):
        m = re.search(r"\{.*\}", cand, re.DOTALL)
        if not m:
            continue
        try:
            return json.loads(m.group(0))
        except Exception:
            continue
    return None


_PASS_WORDS = ("pass", "passed", "ok", "true", "yes")
_FAIL_WORDS = ("fail", "failed", "failure", "no", "false", "not pass",
               "negative")
_UNKNOWN_WORDS = ("unknown", "needs review", "insufficient evidence",
                  "inconclusive", "cannot determine", "undetermined")


def _verdict_word(v):
    """Classify one verdict-bearing VALUE onto the house enum
    pass / fail / unknown (2026-12-09, judge schema hardening).
    Booleans map directly; strings are case/underscore-normalized
    and must land in a known word set — anything else returns None
    (unrecognized) rather than being silently read as a fail,
    which is what every non-pass string used to become at the
    'verdict' key itself."""
    if isinstance(v, bool):
        return "pass" if v else "fail"
    s = str(v).strip().lower().replace("_", " ")
    if s in _PASS_WORDS:
        return "pass"
    if s in _UNKNOWN_WORDS:
        return "unknown"
    if s in _FAIL_WORDS:
        return "fail"
    return None


def _normalize_verdict(parsed):
    """Map a judge reply in a known dialect onto the house contract
    {verdict, evidence}. Returns the normalized dict, or None when the
    reply carries no recognizable verdict. Dialects seen in the wild:
    {verdict: ...} (house), {status: PASS/FAIL, reasons: [...]},
    {result: PASS/FAIL, ...} and {pass: true/false, reason: ...}.
    {conditions_held: [...], conditions_not_held: [...]} (a checklist
    verdict: pass iff nothing is not held; the camelCase spellings
    conditionsHeld/conditionsFailed are the same dialect, 2026-12-08),
    and a verdict object nested
    one level down under a wrapper key (e.g. {"report": {"result":
    "PASS", ...}} — the wrapper itself carries no verdict key).
    Extended 2026-11-25 (review pass, check 637): the two shapes that
    failed as 'missing output keys' on pm_steps 11960/12095.
    A judge that rendered a verdict must not be executed for dialect:
    until 2026-11-13 the worker failed those steps as 'missing output
    keys' and 29 QA checks recorded machinery failures instead of the
    real verdicts their judges had already given. Extended 2026-11-13
    (cycle #172, check 637): three more failures the same morning
    carried {result: PASS/FAIL} and one carried {pass: false} - same
    verdict, different key. A reply with no verdict-bearing key at
    all (e.g. a free-form improvement text) still fails as before:
    no verdict was rendered, so there is nothing to normalize."""
    if not isinstance(parsed, dict):
        return None
    verdict = None
    conditions_evidence = None
    if "verdict" in parsed:
        # The house key is enum-validated (2026-12-09): a value
        # outside the known word sets claims nothing here and the
        # reply falls through to the other dialects / the re-ask,
        # instead of every non-pass string silently becoming a
        # fail. 'unknown' is a first-class verdict from tonight.
        verdict = _verdict_word(parsed["verdict"])
    if verdict is None and "status" in parsed:
        s = str(parsed["status"]).strip().lower()
        if s:
            verdict = ("unknown" if s.replace("_", " ")
                       in _UNKNOWN_WORDS else
                       "pass" if s in _PASS_WORDS else "fail")
    if verdict is None and "result" in parsed:
        r = parsed["result"]
        w = _verdict_word(r)
        if w is not None:
            verdict = w
        elif isinstance(r, str) and r.strip():
            # Permissive tail kept for this dialect: a snapshot's
            # {"result": "STUCK"} is a rendered fail, as before.
            verdict = "fail"
    if verdict is None and "pass" in parsed:
        p = parsed["pass"]
        if isinstance(p, bool):
            verdict = "pass" if p else "fail"
        else:
            s = str(p).strip().lower()
            if s:
                verdict = "pass" if s in _PASS_WORDS else "fail"
    if verdict is None and any(
            k in parsed for k in ("conditions_held", "conditions_not_held",
                                  "conditionsHeld", "conditionsFailed")):
        # camelCase aliases accepted 2026-12-08 (Fix 3a): a real
        # verdict (qa-sbos-site-rulings/article-format-live: 1 held,
        # 4 failed) was discarded because only snake_case was known.
        held = parsed.get("conditions_held", parsed.get("conditionsHeld"))
        not_held = parsed.get("conditions_not_held",
                              parsed.get("conditionsFailed"))
        if held is None:
            held = []
        if not_held is None:
            not_held = []
        if isinstance(held, list) and isinstance(not_held, list):
            verdict = "pass" if not not_held else "fail"
            conditions_evidence = (
                "held: " + ", ".join(str(x) for x in held)
                + "; not held: " + ", ".join(str(x) for x in not_held))
    if verdict is None:
        # Suffixed status dialect (2026-12-09): the verdict rides a
        # key like report_status — {"report_status": "PASS",
        # "details": {...}} failed as 'missing output keys' in the
        # record. Exactly one such key with a classifiable string
        # value counts; a value like "pending" classifies nothing.
        suffixed = [k for k in parsed
                    if isinstance(k, str) and k != "status"
                    and k.lower().endswith("_status")
                    and isinstance(parsed[k], str)
                    and _verdict_word(parsed[k]) is not None]
        if len(suffixed) == 1:
            verdict = _verdict_word(parsed[suffixed[0]])
    if verdict is None and len(parsed) == 1:
        # Single-key criterion verdict (2026-12-09): a gap check's
        # judge answers {"Gap G4": "FAIL"} — the criterion name is
        # the key and the verdict is the whole reply (23 failed
        # steps in the record carried exactly this shape). The key
        # name becomes the evidence label; nothing is invented,
        # and a multi-key reply stays ambiguous on purpose.
        k = next(iter(parsed))
        if isinstance(parsed[k], str):
            w = _verdict_word(parsed[k])
            if w is not None:
                verdict = w
                conditions_evidence = str(k)
    if verdict is None:
        # One level down: the verdict object nested under a wrapper key.
        # Only the unambiguous keys ("verdict"/"result") count here —
        # "status"/"pass" are too generic to trust nested (a queue
        # snapshot's {"status": "pending"} is not a verdict). Exactly
        # one nested verdict-bearing object must exist; otherwise the
        # reply stays unrecognized rather than guessed.
        nested = [v for v in parsed.values()
                  if isinstance(v, dict)
                  and ("verdict" in v or "result" in v)]
        if len(nested) == 1:
            inner = _normalize_verdict(nested[0])
            if inner is not None:
                out = dict(parsed)
                out["verdict"] = inner["verdict"]
                if "evidence" not in out:
                    out["evidence"] = inner.get("evidence", "")
                return out
        return None
    out = dict(parsed)
    out["verdict"] = verdict
    if "evidence" not in out:
        ev = (conditions_evidence or out.get("reasons")
              or out.get("reason") or out.get("rationale"))
        if ev is None:
            det = out.get("details")
            if isinstance(det, str):
                ev = det
            elif det is not None:
                ev = json.dumps(det)[:500]
        out["evidence"] = ev or ""
    return out


MACHINERY_CAUSES = ("needs_payload", "missing_keys", "no_json", "timeout",
                    "packet_too_large")


def _is_timeout(e):
    if isinstance(e, TimeoutError):
        return True
    if isinstance(getattr(e, "reason", None), TimeoutError):
        return True
    return "timed out" in str(e).lower()


def _call_with_retry(raw_call, prompt, max_tokens):
    """One call, plus ONE retry when the call times out (Fix 4,
    2026-12-08 — a timeout was an instant terminal fail; the same
    check could burn a 900 s call every cycle for weeks). Returns
    (raw, usage, duration_s, attempts); re-raises the second error
    when both attempts fail."""
    attempts = 0
    while True:
        attempts += 1
        t0 = time.time()
        try:
            raw, usage, _dur = raw_call(prompt, max_tokens)
            return raw, usage, round(time.time() - t0, 2), attempts
        except Exception as e:
            if _is_timeout(e) and attempts < 2:
                continue
            raise


def _evaluate(raw, keys):
    """Deterministic salvage (Fix 3, first stage): parse, then
    dialect-normalize. Returns {"parsed", "normalized"} when the
    reply satisfies the contract — outright, or via a recognized
    verdict dialect (omitted non-verdict keys are recorded on the
    parsed dict, exactly as the worker has done since 2026-11-13).
    None when there is nothing sound to salvage."""
    parsed = extract_json(raw)
    if parsed is None:
        return None
    normalized = _normalize_verdict(parsed)
    if normalized is not None:
        if normalized.get("verdict") == "unknown" and not str(
                normalized.get("evidence") or "").strip():
            # The unknown escape (2026-12-09) is valid only WITH
            # evidence: an unexplained 'unknown' is a non-answer
            # and goes to the repair re-ask like any other unsound
            # reply — it is never failed as machinery either.
            return None
        omitted = [k for k in keys if k not in normalized]
        if omitted:
            normalized["missing_keys"] = omitted
        return {"parsed": normalized, "normalized": True}
    if all(k in parsed for k in keys):
        return {"parsed": parsed, "normalized": False}
    return None


def _defect(raw, keys):
    """Name why a reply failed the contract, for the repair re-ask."""
    parsed = extract_json(raw)
    if parsed is None:
        return "it contained no JSON object"
    parts = []
    _n = _normalize_verdict(parsed)
    if _n is None and "verdict" in keys:
        parts.append("it rendered no recognizable verdict")
    if _n is not None and _n.get("verdict") == "unknown" and not str(
            _n.get("evidence") or "").strip():
        parts.append("it answered unknown without the evidence "
                     "for why")
    missing = [k for k in keys if k not in parsed]
    if missing:
        parts.append(f"it was missing these keys: {', '.join(missing)}")
    return "; ".join(parts) or "it did not match the required shape"


def _defect_cause_why(raw, keys):
    parsed = extract_json(raw)
    if parsed is None:
        return "no_json", "no JSON object in reply"
    missing = [k for k in keys if k not in parsed]
    if missing:
        return "missing_keys", f"missing output keys: {missing}"
    return "missing_keys", "reply carried no recognizable verdict"


def judge(raw_call, instruction, context, keys, max_tokens,
          call_label="morpheus"):
    """Run one judgment: call → salvage → ONE repair re-ask → done
    or failed (Fixes 1+3+4, 2026-12-08). The re-ask names the defect
    and the exact keys; the worker never fabricates a verdict — a
    reply still unsound after the re-ask fails, with both raw
    replies preserved on the outcome. Cost (usage, duration,
    attempts) rides the outcome either way (Fix 7)."""
    outcome = {"attempts": 0, "duration_s": 0.0, "usage": {}}
    prompt = build_prompt(instruction, context, keys)
    try:
        raw, usage, dur, n = _call_with_retry(raw_call, prompt, max_tokens)
        outcome.update(attempts=n, duration_s=dur, usage=usage)
    except Exception as e:
        outcome.update(
            ok=False, raw="",
            cause="timeout" if _is_timeout(e) else "call_error",
            why=f"{call_label} call: {type(e).__name__}: {e}")
        return outcome
    outcome["raw"] = raw
    verdict = _evaluate(raw, keys)
    if verdict is not None:
        outcome.update(ok=True, repaired=False, **verdict)
        return outcome
    repair_prompt = (
        f"{instruction}\n\nCONTEXT:\n{context}\n\n"
        f"Your previous reply was unusable: {_defect(raw, keys)}. "
        "Reply again with a single JSON object containing exactly "
        f"these output keys: {', '.join(_ordered_keys(keys))} — "
        "no prose, no markdown fences.")
    try:
        raw2, usage2, dur2, n2 = _call_with_retry(
            raw_call, repair_prompt, max_tokens)
        outcome["attempts"] += n2
        outcome["duration_s"] = round(outcome["duration_s"] + dur2, 2)
        merged = dict(outcome["usage"])
        for k, v in (usage2 or {}).items():
            if isinstance(v, (int, float)):
                merged[k] = merged.get(k, 0) + v
        outcome["usage"] = merged
    except Exception as e:
        outcome.update(
            ok=False, first_raw=raw,
            cause="timeout" if _is_timeout(e) else "call_error",
            why=f"repair call: {type(e).__name__}: {e}")
        return outcome
    outcome["raw"] = raw2
    outcome["first_raw"] = raw
    verdict = _evaluate(raw2, keys)
    if verdict is not None:
        outcome.update(ok=True, repaired=True, **verdict)
        return outcome
    cause, why = _defect_cause_why(raw2, keys)
    outcome.update(ok=False, repaired=True, cause=cause, why=why)
    return outcome


def _pulse_machinery(step_key, cause, why, actor=None):
    """Surface a machinery-class failure in Lyra's table (Fix 6,
    2026-12-08). These failures otherwise exist only as pm_steps
    rows a dig has to find; clerk_checkins is what Lyra reads.
    Best-effort: a pulse failure never changes the step outcome."""
    try:
        import sbos_common
        sbos_common.pulse(
            actor or ACTOR,
            f"machinery failure [{cause}] {step_key}: {why}",
            {"class": "machinery", "cause": cause, "step_key": step_key})
    except Exception:
        pass


def _finish(key, status, result):
    """Finish a step on a FRESH connection (see connection discipline)."""
    c = pm_core.conn()
    cur = c.cursor()
    pm_core.finish(cur, key, status, result)
    c.commit()
    c.close()


def run_step(row):
    _sid, key, _title, _kind, _pri, _origin = row
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute("SELECT payload FROM successbrian_os.pm_steps WHERE step_key=%s",
                (key,))
    payload = cur.fetchone()[0] or {}
    c.close()
    instruction = payload.get("instruction", "")
    context = payload.get("context", "")
    keys = payload.get("output_keys") or []
    max_tokens = int(payload.get("max_tokens", 800))
    if not instruction or not keys:
        # Permanent class (cause-coded 2026-12-08): the step itself
        # is malformed — no call is made and none would help.
        why = ("judgment step needs payload.instruction and "
               "payload.output_keys")
        _finish(key, "failed", {"why": why, "cause": "needs_payload",
                                "permanent": True})
        _pulse_machinery(key, "needs_payload", why)
        return f"{key}: FAILED (bad payload)"
    if len(instruction) + len(context) > MAX_PACKET_CHARS:
        # Permanent class (2026-12-09): the same payload fails the
        # same way every time — the remedy is breakdown, raised as
        # a repair case, not another identical call.
        why = "packet too large — needs breakdown"
        _finish(key, "failed",
                {"why": why, "cause": "packet_too_large",
                 "permanent": True,
                 "chars": len(instruction) + len(context)})
        _pulse_machinery(key, "packet_too_large", why)
        return f"{key}: FAILED (packet too large — needs breakdown)"
    outcome = judge(_raw_call, instruction, context, keys, max_tokens)
    cost = {"usage": outcome.get("usage") or {},
            "duration_s": outcome.get("duration_s"),
            "attempts": outcome.get("attempts")}
    raw = outcome.get("raw") or ""
    if outcome["ok"]:
        result = {"parsed": outcome["parsed"], "raw_tail": raw[-500:],
                  **cost}
        if outcome["parsed"].get("verdict") == "unknown":
            # The unknown escape (2026-12-09): a judged outcome,
            # recorded on the result so the QA collect path can
            # honor it — done, not a machinery failure.
            result["outcome"] = "unknown"
        if outcome.get("repaired"):
            result["repaired"] = True
            result["first_raw_tail"] = (outcome.get("first_raw")
                                        or "")[-500:]
        _finish(key, "done", result)
        if result.get("outcome") == "unknown":
            return (f"{key}: DONE (verdict unknown — insufficient "
                    "evidence, recorded as outcome)")
        if outcome.get("normalized"):
            return (f"{key}: DONE (verdict "
                    f"{outcome['parsed']['verdict']}, dialect-normalized"
                    f"{', repaired' if outcome.get('repaired') else ''})")
        if outcome.get("repaired"):
            return f"{key}: DONE (repaired) {json.dumps(outcome['parsed'])[:120]}"
        return f"{key}: DONE {json.dumps(outcome['parsed'])[:160]}"
    result = {"why": outcome["why"], "cause": outcome["cause"],
              "raw_tail": raw[-1000:], **cost}
    if outcome.get("first_raw"):
        result["first_raw_tail"] = outcome["first_raw"][-1000:]
    _finish(key, "failed", result)
    if outcome["cause"] in MACHINERY_CAUSES:
        _pulse_machinery(key, outcome["cause"], outcome["why"])
    return f"{key}: FAILED ({outcome['why']})"


def run_once(limit=1):
    if in_quiet_window():
        print("quiet window (02:00-05:00) — no model calls")
        return []
    c = pm_core.conn()
    cur = c.cursor()
    # B12c: Morpheus NEVER claims sonic-tier judgment steps. Serving
    # sonic work on Morpheus would be downward overflow (forbidden);
    # the sonic-worker owns those (tier='sonic' in the payload).
    rows = pm_core.claim(cur, ACTOR, limit=limit, kinds=["judgment"],
                         exclude_tier="sonic")
    c.commit()
    c.close()
    if not rows:
        print("no judgment steps ready")
        return []
    lines = [run_step(r) for r in rows]
    for line in lines:
        print(line)
    return lines


def dialect_test():
    """Pure dialect probes (no model call, no DB): the exact shapes
    that failed as 'missing output keys' on 2026-11-13 (check 637).
    Prints DIALECT_OK so the gamma-clerk persistence check can run
    it cheaply on every run-due without spending model calls."""
    dialect_cases = [
        ({"result": "PASS", "details": {"workspace_id": 149}}, "pass"),
        ({"result": "FAIL", "reason": "no install report exists"},
         "fail"),
        ({"result": "FAIL"}, "fail"),
        ({"pass": False, "reason": "Lack of evidence"}, "fail"),
        ({"status": "FAIL", "stage": "factcheck",
          "details": "factcheck output does not exist"}, "fail"),
        ({"verdict": "pass", "evidence": "on record"}, "pass"),
        # 2026-11-25 (review pass, check 637): the conditions checklist
        # shape from pm_steps 11960, and a verdict nested one level
        # down under a wrapper key (pm_steps 12095).
        ({"conditions_held": ["body_text_serif"],
          "conditions_not_held": []}, "pass"),
        ({"conditions_held": ["body_text_serif"],
          "conditions_not_held": ["comfortable_reading_size",
                                  "clear_blank_space_between_paragraphs"]},
         "fail"),
        ({"report": {"result": "PASS", "confidence": 0.9}}, "pass"),
        ({"report": {"result": "FAIL", "reason": "queue stuck"}},
         "fail"),
        # 2026-12-08 (Fix 3a): the camelCase conditions dialect.
        ({"conditionsHeld": ["a"], "conditionsFailed": []}, "pass"),
        ({"conditionsHeld": ["a"], "conditionsFailed": ["b"]}, "fail"),
        # 2026-12-09 (judge hardening): the unknown verdict, at the
        # house key and in the result dialect.
        ({"verdict": "unknown", "evidence": "no records either way"},
         "unknown"),
        ({"verdict": "UNKNOWN", "evidence": "thin"}, "unknown"),
        ({"result": "insufficient_evidence", "evidence": "no data"},
         "unknown"),
        # 2026-12-09: the single-key criterion verdict (23 failed
        # steps in the record) and the suffixed status key.
        ({"Gap G4": "FAIL"}, "fail"),
        ({"Gap G7": "PASS"}, "pass"),
        ({"report_status": "PASS", "details": {"a": 1}}, "pass"),
        ({"report_status": "FAIL", "details": "not live"}, "fail"),
    ]
    for raw_in, want in dialect_cases:
        got = _normalize_verdict(raw_in)
        assert got is not None and got["verdict"] == want, (raw_in, got)
    ev = _normalize_verdict({"status": "FAIL", "stage": "factcheck",
                             "details": "factcheck output missing"})
    assert ev["evidence"] == "factcheck output missing", ev
    assert _normalize_verdict(
        {"improvement": "Introduce a quiet-pain detector"}) is None
    # 2026-12-09 negatives: a multi-key criterion map is ambiguous,
    # a non-verdict *_status value classifies nothing, and a
    # garbage string at the verdict key is unrecognized now —
    # it used to be silently read as a fail.
    assert _normalize_verdict(
        {"Gap G4": "FAIL", "Gap G5": "PASS"}) is None
    assert _normalize_verdict({"report_status": "pending"}) is None
    assert _normalize_verdict(
        {"verdict": "banana", "evidence": "x"}) is None
    # Ambiguous or verdict-free nested shapes stay unrecognized.
    assert _normalize_verdict(
        {"a": {"result": "PASS"}, "b": {"result": "FAIL"}}) is None
    assert _normalize_verdict(
        {"snapshot": {"status_counts": {"pending": 1}}}) is None
    ev2 = _normalize_verdict(
        {"conditions_held": ["a"], "conditions_not_held": ["b"]})
    assert ev2["evidence"] == "held: a; not held: b", ev2
    ev3 = _normalize_verdict(
        {"conditionsHeld": ["a"], "conditionsFailed": ["b"]})
    assert ev3["verdict"] == "fail" \
        and ev3["evidence"] == "held: a; not held: b", ev3
    print(f"DIALECT_OK ({len(dialect_cases)} cases; no-verdict reply "
          "still unrecognized)")
    # 2026-12-08 fix-stack probes (pure; stub calls, no model, no DB):
    # the prompt names the keys (Fix 1); a camelCase reply is
    # salvaged without a re-ask (Fix 3a); an evidence-only reply is
    # repaired by ONE re-ask (Fix 3); a twice-bad reply fails
    # cause-coded; a timeout is retried once (Fix 4).
    p = build_prompt("Judge it.", "ctx", ["verdict", "evidence"])
    assert "exactly these output keys: evidence, verdict" in p, p
    assert "one of pass, fail, unknown" in p, p

    def stub_factory(replies):
        state = {"i": 0}

        def _call(prompt, max_tokens):
            r = replies[min(state["i"], len(replies) - 1)]
            state["i"] += 1
            if isinstance(r, Exception):
                raise r
            return r, {"total_tokens": 10}, 0.01
        return _call

    out = judge(stub_factory(
        ['{"conditionsHeld": ["a"], "conditionsFailed": []}']),
        "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert out["ok"] and out["parsed"]["verdict"] == "pass" \
        and not out["repaired"], out
    out = judge(stub_factory(
        ['{"evidence": "only evidence"}',
         '{"verdict": "pass", "evidence": "now with verdict"}']),
        "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert out["ok"] and out["repaired"] and out["attempts"] == 2, out
    out = judge(stub_factory(['{"evidence": "only evidence"}']),
                "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert not out["ok"] and out["cause"] == "missing_keys" \
        and out["first_raw"], out
    out = judge(stub_factory(
        [TimeoutError("timed out"),
         '{"verdict": "fail", "evidence": "e"}']),
        "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert out["ok"] and out["attempts"] == 2, out
    out = judge(stub_factory([TimeoutError("timed out")]),
                "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert not out["ok"] and out["cause"] == "timeout", out
    print("JUDGE_OK (keys pinned in prompt; camelCase salvaged; "
          "one repair re-ask; one timeout retry; causes coded)")
    # 2026-12-09 (judge hardening): unknown WITH evidence is a
    # completed judgment in ONE call — no re-ask spent, no failure;
    # unknown WITHOUT evidence is a non-answer and earns the one
    # repair re-ask, after which a sound reply completes.
    out = judge(stub_factory(
        ['{"verdict": "unknown", "evidence": "no records exist"}']),
        "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert out["ok"] and out["parsed"]["verdict"] == "unknown" \
        and not out["repaired"] and out["attempts"] == 1, out
    out = judge(stub_factory(
        ['{"verdict": "unknown"}',
         '{"verdict": "unknown", "evidence": "searched, nothing"}']),
        "Judge it.", "ctx", ["verdict", "evidence"], 100)
    assert out["ok"] and out["repaired"] \
        and out["parsed"]["verdict"] == "unknown", out
    print("UNKNOWN_OK (unknown+evidence completes in one call; "
          "unknown without evidence is re-asked, never failed)")
    return 0


def selftest():
    dialect_test()
    tag = f"morpheus-selftest-{int(time.time())}"
    c = pm_core.conn()
    cur = c.cursor()
    pm_core.add_step(
        cur, tag, "morpheus worker selftest", kind="judgment", priority=96,
        payload={"instruction": "Read the context and report the color named in it.",
                 "context": "Field note: the test flag planted on the hill is blue.",
                 "output_keys": ["color"], "max_tokens": 300})
    pm_core.add_step(
        cur, f"{tag}-big", "oversize packet selftest", kind="judgment",
        priority=95,
        payload={"instruction": "Summarize.",
                 "context": "x" * (MAX_PACKET_CHARS + 1),
                 "output_keys": ["summary"], "max_tokens": 100})
    c.commit()
    c.close()
    lines = run_once(limit=2)
    joined = "\n".join(lines)
    assert f"{tag}: DONE" in joined and '"blue"' in joined, lines
    print("PASS Morpheus judgment executed, JSON contract validated")
    assert "packet too large" in joined, lines
    print("PASS oversize packet refused — breakdown rule enforced")
    c = pm_core.conn()
    cur = c.cursor()
    cur.execute("DELETE FROM successbrian_os.pm_steps WHERE step_key LIKE %s",
                (tag + "%",))
    c.commit()
    c.close()
    print("PASS cleanup — morpheus worker selftest green")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Morpheus judgment worker")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--limit", type=int, default=1)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--dialect-test", action="store_true",
                    help="pure verdict-dialect probes only (no model, "
                         "no DB) - the cheap QA persistence check")
    args = ap.parse_args(argv)
    if args.dialect_test:
        return dialect_test()
    if args.selftest:
        selftest()
        return 0
    if args.once:
        run_once(limit=args.limit)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
