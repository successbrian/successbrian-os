#!/usr/bin/env python3
"""B22: alpha-side disk guard for node-zero VPS (srv1485029).
Read-only: ssh df from alpha, no writes to the box. Fails loud at
>=95% so a refilling disk is caught before it takes follow-api
/sync down again (2026-11-13..15 outage; disk 100% again
2026-12-14). Cleanup/containment on the box stays Brian-gated."""
import json, re, subprocess, sys, time, urllib.request
from pathlib import Path
STATE = Path(__file__).parent / "pm" / "state" / "vps_disk_guard_state.json"
LOG = Path.home() / "logs" / "vps-disk-guard.log"
LOG_MAX_AGE_MIN = 45  # */20 cadence: >2 missed runs = cron dead
THRESHOLD = 95
MIN_AVAIL_MB = 500
CRITICAL_AVAIL_MB = 50
SUSTAINED_MIN = 60
def parse_pct(df_out):
    m = re.search(r"(\d+)%\s+/\s*$", df_out.strip(), re.M)
    return int(m.group(1)) if m else None
def parse_avail_mb(df_out):
    m = re.search(r"\s([\d.]+)([KMGT]?)\s+\d+%\s+/\s*$", df_out.strip(), re.M)
    if not m: return None
    mult = {"": 1/1048576, "K": 1/1024, "M": 1, "G": 1024, "T": 1024*1024}[m.group(2)]
    return round(float(m.group(1)) * mult)
def classify(pct, avail):
    if pct is None: return "UNREADABLE"
    if avail is not None and avail < CRITICAL_AVAIL_MB: return "CRITICAL"
    if pct >= THRESHOLD or (avail is not None and avail < MIN_AVAIL_MB): return "FULL"
    return "OK"
def escalate(tier, serving, dur_min=0):
    # Disk-full while still serving is urgent; disk-full AND not
    # serving is the outage itself -- name it differently so the
    # flip is unmissable in QA output (cycle 2311). Sustained at
    # tier >=60m while still serving is its own name (cycle 2314):
    # exposure time, not just fullness, is what a review judges.
    # _DOWN outranks _SUSTAINED: outage beats duration.
    if tier in ("CRITICAL", "FULL") and not serving:
        return tier + "_DOWN"
    if tier in ("CRITICAL", "FULL") and dur_min >= SUSTAINED_MIN:
        return tier + "_SUSTAINED"
    return tier
def update_state(tier, now, state):
    # Duration-at-tier tracking (cycle 2312): a single CRITICAL line
    # says "full now"; critical_since_min says how long it has sat
    # there, which is what a review needs to judge exposure. First
    # observation by this code starts the clock -- never backdated.
    if tier in ("CRITICAL", "FULL"):
        # Tier change restarts the clock (cycle 2313): at_tier_min must
        # mean time in THIS tier, not time since a milder tier began.
        since = state.get("since") if state.get("tier") == tier else None
        since = since or now
        # Episode clock (cycle 2316): at_tier resets on tier change,
        # but total exposure must not -- a FULL hour then a CRITICAL
        # hour is a 2h episode, and recovery total_min must say so.
        episode = state.get("episode_since") or state.get("since") \
            if state.get("tier") in ("CRITICAL", "FULL") else None
        episode = episode or now
        return {"tier": tier, "since": since,
                "episode_since": episode}, int((now - since) // 60)
    return {}, 0
def recovery(tier, now, state):
    # Recovery record (cycle 2315): when cleanup finally lands, the
    # OK line alone loses how long the box sat full. Name the
    # transition + total exposure so a review can close B22 from
    # guard output alone. No prior bad tier = no recovery line.
    start = state.get("episode_since") or state.get("since")
    if tier == "OK" and state.get("tier") in ("CRITICAL", "FULL") and start:
        return state["tier"], int((now - start) // 60)
    return None, 0
def episode_min(state, now):
    # Total exposure (cycle 2323): at_tier_min resets on tier change,
    # so a FULL hour + CRITICAL hour read as 60m in the live line
    # while recovery would say 120m. Print both so the live line
    # and the recovery line agree on total time sat full.
    start = state.get("episode_since") or state.get("since")
    return int((now - start) // 60) if start else 0
def pulse_events(tier, serving, ep_min, pulsed):
    # Lyra visibility (cycle 2326): the guard wrote only its log +
    # state file, so a sustained-critical episode never reached
    # clerk_checkins -- Lyra's common table was blind to it. Pulse
    # once per episode per event (enter / sustained / down); the
    # pulsed markers in state make repeats impossible, and a
    # mid-episode deploy pulses the missing events once.
    keys = []
    if tier in ("CRITICAL", "FULL"):
        if "enter" not in pulsed: keys.append("enter")
        if ep_min >= SUSTAINED_MIN and "sustained" not in pulsed:
            keys.append("sustained")
        if not serving and "down" not in pulsed: keys.append("down")
    return keys
def send_pulse(event, tier, pct, avail, ep_min, serving, total_min=0):
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from sbos_common import pulse
    except Exception:
        return False
    if event == "recovered":
        msg = (f"node-zero disk recovered from {tier} after "
               f"{total_min}m: pct={pct} avail_mb={avail} (B22)")
    else:
        msg = (f"node-zero disk {tier} [{event}]: pct={pct} "
               f"avail_mb={avail} episode_min={ep_min} "
               f"serving={'yes' if serving else 'no'} "
               f"-- B22, cleanup Brian-gated")
    return pulse("vps-disk-guard", msg,
                 {"event": event, "tier": tier, "pct": pct,
                  "avail_mb": avail, "episode_min": ep_min,
                  "serving": serving, "total_min": total_min})
def log_fresh(age_min):
    # Freshness (cycle 2321): QA1186 only proves the crontab line
    # exists; a stuck flock / broken wrapper would freeze the log
    # and the duration state silently. Age is the proof it ran.
    return age_min is not None and age_min <= LOG_MAX_AGE_MIN
def load_state():
    try: return json.loads(STATE.read_text())
    except Exception: return {}
def save_state(state):
    try:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state))
    except Exception: pass
def format_impact(site_code, api_ok):
    serving = site_code == 200 and api_ok is True
    return f"serving={'yes' if serving else 'no'} site={site_code} follow_api_ok={api_ok}"
def probe_impact():
    site_code = None; api_ok = None
    try:
        with urllib.request.urlopen("https://successbrianvps.com/", timeout=10) as r:
            site_code = r.status; r.read(200)
    except Exception:
        site_code = None
    try:
        with urllib.request.urlopen("https://successbrianvps.com/follow-api/health", timeout=10) as r:
            api_ok = json.loads(r.read().decode("utf-8", "replace")).get("ok") is True
    except Exception:
        api_ok = None
    return site_code == 200 and api_ok is True, format_impact(site_code, api_ok)
def main():
    if "--selftest" in sys.argv:
        assert parse_pct("/dev/sda1 193G 193G 32M 100% /") == 100
        assert parse_pct("/dev/sda1 193G 100G 93G 52% /") == 52
        assert parse_pct("garbage") is None
        assert parse_avail_mb("/dev/sda1 193G 193G 20M 100% /") == 20
        assert parse_avail_mb("/dev/sda1 193G 100G 93G 52% /") == 93*1024
        assert parse_avail_mb("garbage") is None
        assert parse_avail_mb("/dev/sda1 193G 193G 92K 100% /") == 0
        assert parse_avail_mb("/dev/sda1 193G 193G 0 100% /") == 0
        assert classify(100, 0) == "CRITICAL"
        assert classify(100, 20) == "CRITICAL"
        assert classify(96, 400) == "FULL"
        assert classify(52, 93*1024) == "OK"
        assert format_impact(200, True) == "serving=yes site=200 follow_api_ok=True"
        assert format_impact(200, None).startswith("serving=no")
        assert format_impact(None, False).startswith("serving=no")
        assert escalate("CRITICAL", True) == "CRITICAL"
        assert escalate("CRITICAL", False) == "CRITICAL_DOWN"
        assert escalate("FULL", False) == "FULL_DOWN"
        assert escalate("OK", False) == "OK"
        assert escalate("CRITICAL", True, 59) == "CRITICAL"
        assert escalate("CRITICAL", True, 60) == "CRITICAL_SUSTAINED"
        assert escalate("FULL", True, 120) == "FULL_SUSTAINED"
        assert escalate("CRITICAL", False, 120) == "CRITICAL_DOWN"
        st, d = update_state("CRITICAL", 1000, {})
        assert st == {"tier": "CRITICAL", "since": 1000, "episode_since": 1000} and d == 0
        st, d = update_state("CRITICAL", 1000 + 3660, st)
        assert st["since"] == 1000 and d == 61
        st2, d = update_state("CRITICAL", 1000 + 7200, {"tier": "FULL", "since": 1000})
        assert st2 == {"tier": "CRITICAL", "since": 8200, "episode_since": 1000} and d == 0
        st, d = update_state("OK", 5000, st)
        assert st == {} and d == 0
        assert recovery("OK", 1000 + 7260, {"tier": "CRITICAL", "since": 1000}) == ("CRITICAL", 121)
        assert recovery("OK", 5000, {}) == (None, 0)
        assert recovery("CRITICAL", 5000, {"tier": "CRITICAL", "since": 1000}) == (None, 0)
        # FULL 1h -> CRITICAL 1h -> OK: total exposure 120m, not 60m
        assert recovery("OK", 1000 + 7200,
            {"tier": "CRITICAL", "since": 4600, "episode_since": 1000}) == ("CRITICAL", 120)
        assert episode_min({"episode_since": 1000}, 1000 + 7260) == 121
        assert episode_min({"since": 1000}, 1000 + 3660) == 61
        assert episode_min({}, 5000) == 0
        assert pulse_events("CRITICAL", True, 10, []) == ["enter"]
        assert pulse_events("CRITICAL", True, 90, ["enter"]) == ["sustained"]
        assert pulse_events("CRITICAL", False, 90, ["enter", "sustained"]) == ["down"]
        assert pulse_events("CRITICAL", True, 90, ["enter", "sustained"]) == []
        assert pulse_events("OK", True, 0, []) == []
        assert log_fresh(0) and log_fresh(45)
        assert not log_fresh(46) and not log_fresh(None)
        print("VPS_DISK_GUARD_SELFTEST_OK"); return 0
    if "--log-fresh" in sys.argv:
        try: age = int((time.time() - LOG.stat().st_mtime) // 60)
        except Exception: age = None
        word = "FRESH" if log_fresh(age) else "STALE"
        print(f"VPS_DISK_LOG_{word} age_min={age} max_age_min={LOG_MAX_AGE_MIN}")
        return 0 if log_fresh(age) else 1
    r = subprocess.run(["ssh","-o","ConnectTimeout=15","-o","BatchMode=yes",
                        "root@100.118.196.66","df -h / | tail -1"],
                       capture_output=True, text=True, timeout=40)
    pct = parse_pct(r.stdout); avail = parse_avail_mb(r.stdout)
    if pct is None:
        print(f"VPS_DISK_UNREADABLE rc={r.returncode} out={r.stdout.strip()[:120]} err={r.stderr.strip()[:120]}")
        return 1
    tier = classify(pct, avail)
    prior = load_state()
    was_tier, total_min = recovery(tier, int(time.time()), prior)
    state, dur_min = update_state(tier, int(time.time()), prior)
    if tier in ("CRITICAL", "FULL"):
        serving, impact = probe_impact()
        ep_min = episode_min(state, int(time.time()))
        pulsed = list(prior.get("pulsed") or []) \
            if prior.get("tier") in ("CRITICAL", "FULL") else []
        if serving and "down" in pulsed:
            pulsed.remove("down")  # re-arm if it drops again
        for ev in pulse_events(tier, serving, ep_min, pulsed):
            if send_pulse(ev, tier, pct, avail, ep_min, serving):
                pulsed.append(ev)
        state["pulsed"] = pulsed
        save_state(state)
        print(f"VPS_DISK_{escalate(tier, serving, dur_min)} pct={pct} avail_mb={avail} threshold={THRESHOLD} min_avail_mb={MIN_AVAIL_MB} critical_avail_mb={CRITICAL_AVAIL_MB} at_tier_min={dur_min} episode_min={ep_min} sustained_min={SUSTAINED_MIN} {impact} df={r.stdout.strip()}")
        return 1
    if was_tier:
        send_pulse("recovered", was_tier, pct, avail, 0, True, total_min)
    save_state(state)
    if was_tier:
        print(f"VPS_DISK_OK pct={pct} avail_mb={avail} recovered_from={was_tier} total_min={total_min}")
    else:
        print(f"VPS_DISK_OK pct={pct} avail_mb={avail}")
    return 0
if __name__ == "__main__":
    sys.exit(main())
