#!/usr/bin/env python3
"""Health-scout GitHub harvester — find commit emails from health-related repos.
Usage: python3 health_github_harvest.py
Output: LEAD:First|Last|email|repo|stars★|topic lines + TOTAL:N at end.

STATUS (Aug 14 evening, 4th run of day): 22 net-new people / 24 emails (666 people / 604 emails cumulative).
  Date-qualified pushed:>2026-08-14 = 0 repos for ALL 14 terms (window advanced too far — nothing pushed
    after midnight UTC yet). Date sweep temporarily dry; use >2026-08-15 next run.
  Retinopathy page-depth is the ONLY live vein: detection p12-16, segmentation p4-6, classification p2-3
    mined this run (22 net-new). Fresh angles retinal+image+diabetes / fundus+image+classification /
    diabetic+retinopathy+grading all productive. Detection repo has 3,188 total — still deep.
  Next: detection p17+ (sort=stars), segmentation p7+, classification p4+, and date-sweep >2026-08-15.
"""
import urllib.request, json, sys, random, re, time

# === Residual #19 pass 2 — Aug 17. Broader fresh date-qualified sweep + brand terms. ===
TOPICS = []  # date-qualified sweep retired — fully dry as of Aug 20 run #4

# run #20 (Aug 26, date-qualified fresh-window sweep): pushed:>2026-08-12 across 22 of 24
#   health terms (git clone --depth 30, zero core API). 17 raw candidates -> 6 net-new
#   after email dedup vs DB (11 dupes incl. Alice Carr, Yannis, Roberto, Raul, Justin
#   Willhite x2, Chad Larson x3, Geovanny, Romain Blachier). 1 brand skip ("The Esthetics
#   Hub Nairobi"). Leads: Daniel Heise (bgmon), Jeevika Hunnurkar (diabetes_risk_prediction),
#   Michael Forsythe Robinson (FEP metabolic), Chris Demeke (SugarClock), Noha Haneen
#   (NHANES T2D), Priyom Roy Sammo (Diabetes_Ai). DB 1248->1254 people, 1231->1237 emails.
#   The date-qualified sweep remains the ONLY productive angle at ~100% saturation.


# Last productive vein: diabetic retinopathy page-depth (sort=stars). Aug 22 run #1
# mined detection p44-49, segmentation p34-39, classification p31-36 (9 net-new).
# run #2: detection p50-54, classification p37-41 (9 net-new).
# run #3: detection p55-59, classification p42-46 (5 net-new).
# run #4 (Aug 26): detection p60-64, classification p47-49 (8 net-new); classification
#   p50-51 rate-limited (403).
# run #5 (Aug 26): detection p65-69, classification p50-54 (7 net-new, 1 dupe, 1 bad-name skip).
# run #6 (Aug 26): detection p70-74, classification p55-59 (10 net-new from 12 raw; 1 email dupe
#   Archee Sinha, 1 intra-batch dupe Ali Murat Cevik x2). detection p70/p75 empty, p71-74 yielded.
#   Advance detection p75+, classification p60+.
# run #7 (Aug 24): detection p75-79 + classification p60-64 main pass (4 net-new), then push
#   detection p80-81 + classification p65-66 (2 net-new). 6 net-new / 8 raw total; 2 email dupes
#   (Sai Charan Veshala, Maryam Mahmoud). classification p66 empty. DB 1131->1137 people,
#   1114->1120 emails. Advance detection p82+, classification p67+.
# run #8 (Aug 24): detection p82-86 + classification p67-71 (8 net-new / 8 raw, 0 dupes).
#   detection p82 (Mikhaylov), p83 (Agarwal); p84-86 empty. classification p67 (Opoku), p68
#   (Aliyu Ahmad + Sanusi Mubaraq), p70 (Zimmerman), p71 (Johnson + Kulkarni); p69 empty.
#   DB 1137->1145 people, 1120->1128 emails. detection tail thinning (p84-86 empty);
#   classification still rich. Advance detection p87+, classification p72+.
# run #9 (Aug 24): detection p87-91 + classification p72-76 (11 net-new / 12 raw, 1 email dupe
#   Paul Johnson paul@paulrjohnson.net). detection p87 (Kumar), p88 (Rana + Li), p89 (Bhuiyan +
#   Serrudo Careaga), p90 (Akoda), p91 (Gangishetty + Shekar) — ALL detection pages yielded.
#   classification p72 (Bansal + Madata), p76 (You); p73-75 empty. DB 1145->1156 people,
#   1151->1162 emails. detection still alive (8 leads) — do NOT drop yet. Advance detection
#   p92+, classification p77+. Normalizations: Gangishetty Shivaprasad (surname-first Telugu)
#   -> Shivaprasad Gangishetty; Eloy Ricardo Serrudo Careaga -> Eloy Serrudo Careaga (drop
#   middle); Mariam Khamis Madata -> Mariam Madata (drop patronymic).
# run #10 (Aug 24): detection p92-96 + classification p77-81 (10 net-new / 11 raw, 1 skip).
#   detection p93 (Iglovikov + Elsayed), p94 (Singh), p95 (Zaburunov + Licet), p96 (Min);
#   p92 yielded only "JAMV Developer" role account (developer@jamv.model — skip, role email).
#   classification p77 (Sikder + Rabbani), p81 (Mohanty + Bhor); p78-80 empty. DB 1156->1166
#   people, 1162->1172 emails. detection still rich (6 leads), classification thinning (4 leads
#   / 5 pages, p78-80 gap). Advance detection p97+, classification p82+.
# run #11 (Aug 24): detection p97-101 + classification p82-86 (6 net-new / 7 raw, 1 email dupe
#   Swarali Kulkarni swarali29kulkarni@gmail.com). detection p97 (Katkar), p98 (Gupta), p99
#   (Venkatesh), p101 (Kulkarni-dupe); p100 empty. classification p82 (Dhinojwala), p83
#   (Prakash + Cong Khai Dang); p84-86 empty. DB 1166->1172 people, 1149->1155 emails.
#   detection still yielding (3 net-new), classification thinning (2 leads, p84-86 empty).
#   Advance detection p102+, classification p87+. Normalizations: "hatim dhinojwala" ->
#   Hatim Dhinojwala (titlecase); Vietnamese surname-first "Dang Cong Khai" -> Cong Khai Dang.
# run #12 (Aug 24): detection p102-106 + classification p87-91 (6 net-new / 7 raw, 1 email dupe
#   Zahra Esparghami zahra.espar22@gmail.com). detection p103 (Mahmud), p105 (Rani); p102/104/106
#   empty. classification p88 (Nouyed + Patil), p89 (Sombowadile), p91 (Baffa); p87 dupe, p90 empty.
#   DB 1172->1178 people, 1155->1161 emails. detection thinning (2 leads/5 pages), classification
#   still rich (4 leads/5 pages). Advance detection p107+, classification p92+.
#   Normalization: "Mauri Ericson Sombowadile" -> Mauri Sombowadile (drop middle Ericson).
# run #13 (Aug 26/27): detection p107-110 + classification p92-96 (10 net-new / 10 raw, 0 dupes).
#   detection p107 (Sukumaran), p108 (Dubbaka + Tiwari), p109 (Puli), p110 (Sharma + Chandhan);
#   p111 empty. classification p94 (Cholayil), p95 (Kumar), p96 (Saloi + Jayaprakash); p92-93 empty.
#   49 API calls. DB 1178->1188 people, 1161->1171 emails. detection re-yielding (6 leads/5 pages)
#   after p102-106 thinning; classification steady (4 leads/5 pages). Advance detection p112+,
#   classification p97+.
# run #14 (Aug 25): detection p112-116 + classification p97-101 (5 net-new / 5 raw, 0 dupes).
#   detection p113 (Suryawanshi), p116 (Nukala + Jayawardana); p112/114/115 empty.
#   classification p100 (Sahu), p101 (Kant); p97-99 empty. 49 API calls. DB 1188->1193 people,
#   1194->1199 emails. detection thinning (3 leads/5 pages), classification thinning (2 leads/5 pages).
#   Advance detection p117+, classification p102+.
# run #15 (Aug 25): detection p117-123 + classification p102-108 (7 net-new / 7 raw, 0 dupes).
#   Main pass detection p117-121 (Guo Xinru p118, Pankaj Diwan p119, Anas Saradar p121) +
#   classification p102-106 (Jahirul Islam Amsa p106); p117/120 empty, p102-105 empty.
#   Push pass detection p122-123 (Rayaq Siddiqui, Yasin Sarisaman, Alhaj Shaikh) +
#   classification p107-108 (empty). ~60 API calls. DB 1193->1200 people, 1176->1183 emails.
#   Yield flattening hard (~3.5 leads/5 pages, 40% page hit). Advance detection p124+,
#   classification p109+. Normalization: Turkish dotless-ı (Sarısaman -> Sarisaman).
# run #16 (Aug 25): detection p124-125 + classification p109-113 (9 net-new / 9 raw, 0 dupes).
#   detection p124 (Avani Nambiar), p125 (Timothy Man); p126/127/128 = HTTP 422 = GitHub
#   1000-result search ceiling — DETECTION EXHAUSTED, no further pages. classification p110
#   (Sai Mounika Balla), p111 (Aman Thapliyal + Nasma Abdelaziz), p112 (Gurshan Singh), p113
#   (Chaithanya Kumar Reddy + Palagiri Jitendra Reddy + Safaa Osman); p109 empty. 35 API calls.
#   DB 1200->1209 people, 1183->1192 emails. classification still rich (7 leads/5 pages).
#   Advance classification p114+. Normalizations: Sai Mounika Balla (2-word given name),
#   Chaithanya Kumar Reddy (Kumar=middle), Palagiri Jitendra Reddy -> Jitendra Palagiri
#   (surname-first Telugu, drop caste suffix).
# run #17 (Aug 25): classification p114-118 (5 net-new / 5 raw, 0 dupes). p114 (Rouba Belgacem),
#   p115 (Praneeth Puppala + Nhowmitha Suresh), p116 (Amulya Polisetty), p118 (Camilo Plata);
#   p117 empty. 24 API calls. DB 1209->1214 people, 1192->1197 emails. Advance classification
#   p119+. NOTE: classification now ~7 pages from its own 1000-result ceiling (p125) — this is
#   the LAST remaining vein in the entire niche; after ~2 more cycles it bottoms out and the
#   health-scout cron returns 0 net-new. Surface niche-rotation to Brian imminently.
# run #18 (Aug 26): classification p119-123 (5 net-new / 6 raw, 1 intra-batch email dupe
#   Arafat Hosen arafat.hosen@hotmail.com appears as both "HOSEN ARAFAT" and "ARAFAT HOSEN").
#   p119 (Sarvesh Jamadar), p120 (Arafat Hosen), p121 (Divyansh Sevta), p122 (Anurag Vashisht,
#   IIT Roorkee), p123 (Sayed Mamun, AIUB student). 22 API calls. DB 1214->1219 people,
#   1197->1202 emails. Advance classification p124+ (FINAL 2 pages before 1000-result ceiling).
# run #19 (Aug 26): classification p124-125 (FINAL 2 pages). 9 net-new / 16 raw repos.
#   Script's random repos[:4] sampling returned TOTAL:0 — the 4 sampled repos/page were all
#   noreply/single-name; the 9 valid leads were found by manually inspecting ALL 8 repos/page.
#   Leads: Sahil Acharya, Ubaidullah Zahid (umt.edu.pk), Aiswarya Kotla, Shruthi Kathroju,
#   Jay Jahagirdar, Mahd Bin Naeem (xylexa.ai), Edward Ricaldo, Pir Bakhsh, Manoj Varatha.
#   1 email dupe (Mayank Deshmukh mayankj.deshmukh1@gmail.com). DB 1239->1248 people,
#   1222->1231 emails. p126+ = HTTP 422 (GitHub 1000-result ceiling) = CLASSIFICATION EXHAUSTED.
#   🔴 NICHE FULLY SATURATED — no pages remain in any vein. ROTATE THIS CRON.
#   PITFALL (tail-end sampling): repos[:4] after shuffle drops valid leads at vein tail where
#   >50% of repos are noreply — inspect ALL repos/page before declaring a page empty.
PAGE_DEPTH_TOPICS = {}

# ⛔ SATURATED residual #9 (all page-1 dupes — rotate out):
#   nutritional+epidemiology+data p1 (Pavel, Chen, Gunter all dupes),
#   maternal+health+data+analysis p1 (Payal, Jesse, Adetomiwa all dupes),
#   health+disparity+data+analysis p1 (Kolade, Muhammad, Angela all dupes),
#   disease+burden+global+health p1 (Danso, Kehinde all dupes),
#   cancer+registry+analysis p1 (Kambala dupe),
#   environmental+health+exposure+analysis p1 (Akilan, elham dupes)
# ⛔ EARLIER SATURATED residual #8:
#   hypertension+data+analysis p1 (Abaynesh dupe), obesity+epidemiology+analysis p1 (Rohan, Olajide dupes),
#   child+mortality+analysis p1 (Khalid dupe), public+health+mortality+analysis p1 (Cesar, Akilan, CHRISTABEL all dupes),
#   global+health+data+analysis p1 (Shanlong, Uyiomo all dupes), cardiovascular+disease+analysis (6/8 non-health, 0 leads)
# ⛔ EARLIER SATURATED residual #7:
# ⛔ EARLIER DEPLETED (skip permanently):
#   biostatistics+clinical+trial+analysis, epidemiology+public+health+data,
#   glucose+biosensor+wearable+bluetooth, diabetes+diet+management+app,
#   health+data+analytics+clinical, continuous+glucose+monitor+app+open,
#   glucose+sensor+raspberry+pi, glucose+monitor+esp32,
#   blood+sugar+monitoring+iot, diabetes+management+platform+open+source,
#   wegovy, rybelsus, GLP-1+agonist, mounjaro, zepbound,
#   Ozempic, glp-1, Libre, Dexcom, CGM, Nightscout, Tidepool,
#   xDrip, DIY-looping, blood-sugar, diabetes-monitor, metabolic-health,
#   fasting, carb, A1C, glycemic, type1, insulin-dose, SGLT2, metformin,
#   diabetes-coach, berberine, cinnamon,
#   T1D+prediction, HbA1c+prediction, all prediction-model angles,
#   glucose+apple+watch, diabetes+viz, wearable+sensor,
#   freestyle+libre+3, AID+automated, glucose+data+export,
#   blood+glucose+ml, diabetes+community, dexcom+stelo, libre+3+bluetooth,
#   glucose+spike, continuous+glucose+monitor+bluetooth,
#   prediabetes+tracker (p4+), diabetes+remission,
#   pcos+insulin+resistance+app, glucose+monitor+diy+hardware,
#   nutrition+diabetes+coach+app, diabetes+food+tracker+app,
#   cgm+bluetooth+arduino, insulin+resistance+diet+tracker,
#   glucose+monitor+wearable+diy, type+2+diabetes+diet+tracker+app,
#   cgm+data+analytics+dashboard, chronic+disease+self+management+app,
#   obesity+intervention+mobile+app, cardiometabolic+health+tracker,
#   clinical+research+data+analysis+portfolio, public+health+informatics+portfolio,
#   health+informatics+clinical+portfolio, medical+data+science+portfolio+github.io,
#   glucose+monitor+machine+learning+open, diabetes+clinical+decision+support,
#   diabetes+management+dashboard+app, cgm+data+export+analysis,
#   insulin+pump+OR+pen+tools (page 1), survival+analysis+clinical+trial,
#   semaglutide+tracker, tirzepatide+tracker, insulin+resistance+tracker

BIG_ORGS = {'microsoft','google','meta','openai','nvidia','amazon','apple','facebook',
            'intel','ibm','oracle','alibaba','tencent','baidu','api-evangelist'}  # Kin Lane's ~25 thin API-wrapper repos flood date-qualified health searches

BAD_EMAILS = ['noreply.github.com','users.noreply.github.com','users.noreply.huggingface.co',
              'action@github.com','example.com','example.org','test.com','localhost.localdomain',
              '.home','.lan','.internal','.fritz.box','.box','.mynetworksettings.com',
              'health-scout.local']  # mDNS/private TLD + Apple private-network + fabricated

BAD_NAMES = ['dependabot','bot','github-actions','renovate','codecov','semantic-release',
             'imgbot','auto-merge','greenkeeper','cursor','windsurf','copilot','cline','aider','devin',
             'your name']

NON_HEALTH = ['GLPI','ITIL','asset management','inventory','ticketing',
    'css','css3','sass','less','tailwind','bootstrap',
    'react','vue','angular','next.js','nuxt','svelte',
    'blockchain','crypto','bitcoin','ethereum','nft',
    'docker','kubernetes','terraform','ansible',
    'api wrapper','sdk','client library',
    'TRT','testosterone','hormone replacement',
    'car','vehicle','automotive',
    'subgrid','circumgalactic','cosmology','galaxy']  # "CGM" = circumgalactic medium astrophysics false positive

def is_bad_email(email):
    """Check if email is undeliverable — includes campus WiFi IP domains."""
    if not email or '@' not in email: return True
    el = email.lower()
    for b in BAD_EMAILS:
        if b in el: return True
    domain = el.split('@')[1]
    if '.' not in domain: return True
    # Check mDNS / private TLDs (.local, .home, .lan, .internal)
    for tld in ('.local', '.home', '.lan', '.internal'):
        if domain.endswith(tld): return True
    # Campus WiFi IP-based domains (e.g. @169-231-142-243.wireless.ucsb.edu)
    if re.search(r'@\d+-\d+-\d+-\d+\.', el): return True
    return False

def is_bad_name(name):
    if not name: return True
    nl = name.lower()
    for b in BAD_NAMES:
        if b in nl: return True
    name_clean = name.split('(')[0].split('|')[0].strip()
    # Remove [SSW] and similar bracket suffixes
    name_clean = re.sub(r'\s*\[.*?\]\s*', ' ', name_clean).strip()
    parts = name_clean.split()
    if len(parts) < 2 or len(parts[0]) < 2 or len(parts[-1]) < 2: return True
    return False

def is_non_health(repo):
    desc = (repo.get('description') or '').lower()
    name = repo['full_name'].lower()
    topics_list = [t.lower() for t in repo.get('topics', [])]
    combined = f"{desc} {' '.join(topics_list)} {name}"
    for kw in NON_HEALTH:
        if kw.lower() in combined: return True
    return False

def fetch_json(url, timeout=15):
    req = urllib.request.Request(url, headers={
        "Accept":"application/vnd.github.v3+json",
        "User-Agent":"health-scout-cron/1.8"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())

def get_commits(full_name, per_page=5):
    try:
        return fetch_json(f"https://api.github.com/repos/{full_name}/commits?per_page={per_page}", timeout=10)
    except: return []

def main():
    all_leads = []
    seen = set()
    api_calls = 0

    if not TOPICS and not PAGE_DEPTH_TOPICS:
        print("NICHE:FULLY_SATURATED — all angles depleted. Retire this cron.", file=sys.stderr)
        print("TOTAL:0")
        print("API_CALLS:0")
        return

    label = "fresh angles" if TOPICS else "page depths only"
    print(f"=== Health Scout — {label}, all p1 angles saturated ===", file=sys.stderr)

    for topic in TOPICS:
        if api_calls >= 55: break
        url = f"https://api.github.com/search/repositories?q={topic}&sort=updated&per_page=8"
        try:
            data = fetch_json(url)
            api_calls += 1
            repos = data.get('items', [])
            print(f"TOPIC:{topic} → {len(repos)} repos", file=sys.stderr)
            random.shuffle(repos)

            for repo in repos[:6]:
                owner = repo['owner']['login'].lower()
                if owner in BIG_ORGS: continue
                if is_non_health(repo):
                    print(f"  SKIP:{repo['full_name']} (non-health)", file=sys.stderr)
                    continue

                commits = get_commits(repo['full_name'])
                api_calls += 1

                for c in commits:
                    email = c['commit']['author']['email']
                    name = c['commit']['author']['name']
                    if is_bad_email(email) or is_bad_name(name): continue
                    name_clean = name.split('(')[0].split('|')[0].strip()
                    name_clean = re.sub(r'\s*\[.*?\]\s*', ' ', name_clean).strip()
                    # Strip degree/professional suffixes (MPH, MD, PhD, etc.)
                    name_clean = re.sub(r'\s+(MPH|MD|PhD|RN|MSc|DrPH|DNP|PA-C|DO|MBBS|MSW|RD|DPT)\b', '', name_clean, flags=re.IGNORECASE).strip()
                    parts = name_clean.split()
                    if len(parts) < 2: continue  # Re-check after suffix removal
                    if parts[0].rstrip('.').lower() in {'dr','mr','mrs','ms','prof','md','sk','syed','haji','mohd','mohammed'}:
                        parts = parts[1:]
                        if len(parts) < 2: continue  # Honorific title ("Dr." w/ period)
                    if re.match(r'^[A-Za-z]\.?$', parts[0]) and len(parts) > 2:
                        parts = parts[1:]  # strip single-letter initial (e.g. "M. Arslan Hafeez")
                    fn, ln = parts[0], ' '.join(parts[1:])
                    key = f"{fn.lower()}|{ln.lower()}|{email.lower()}"
                    if key in seen: continue
                    seen.add(key)
                    all_leads.append({'first':fn,'last':ln,'email':email,
                        'repo':repo['full_name'],'stars':repo['stargazers_count'],'topic':topic})
        except Exception as e:
            print(f"FAIL:{topic}:{e}", file=sys.stderr)

    # Page depth scan
    for topic, pages in PAGE_DEPTH_TOPICS.items():
        for page in pages:
            if api_calls >= 55: break
            url = f"https://api.github.com/search/repositories?q={topic}&sort=stars&per_page=8&page={page}"
            try:
                time.sleep(7)  # throttle: search API is 10 req/min unauthenticated (sleep(3) blew the bucket Aug 26 run #4)
                data = fetch_json(url)
                api_calls += 1
                repos = data.get('items', [])
                if not repos: break
                random.shuffle(repos)
                for repo in repos[:4]:
                    owner = repo['owner']['login'].lower()
                    if owner in BIG_ORGS: continue
                    if is_non_health(repo): continue
                    commits = get_commits(repo['full_name'])
                    api_calls += 1
                    for c in commits:
                        email = c['commit']['author']['email']
                        name = c['commit']['author']['name']
                        if is_bad_email(email) or is_bad_name(name): continue
                        name_clean = name.split('(')[0].split('|')[0].strip()
                        name_clean = re.sub(r'\s*\[.*?\]\s*', ' ', name_clean).strip()
                        # Strip degree/professional suffixes (MPH, MD, PhD, etc.)
                        name_clean = re.sub(r'\s+(MPH|MD|PhD|RN|MSc|DrPH|DNP|PA-C|DO|MBBS|MSW|RD|DPT)\b', '', name_clean, flags=re.IGNORECASE).strip()
                        parts = name_clean.split()
                        if len(parts) < 2: continue  # Re-check after suffix removal
                        if parts[0].rstrip('.').lower() in {'dr','mr','mrs','ms','prof','md','sk','syed','haji','mohd','mohammed'}:
                            parts = parts[1:]
                            if len(parts) < 2: continue  # Honorific title
                        if re.match(r'^[A-Za-z]\.?$', parts[0]) and len(parts) > 2:
                            parts = parts[1:]  # strip single-letter initial
                        fn, ln = parts[0], ' '.join(parts[1:])
                        key = f"{fn.lower()}|{ln.lower()}|{email.lower()}"
                        if key in seen: continue
                        seen.add(key)
                        all_leads.append({'first':fn,'last':ln,'email':email,
                            'repo':repo['full_name'],'stars':repo['stargazers_count'],
                            'topic':f"{topic}_p{page}"})
            except Exception as e:
                print(f"FAIL:{topic}_p{page}:{e}", file=sys.stderr)

    for lead in all_leads:
        print(f"LEAD:{lead['first']}|{lead['last']}|{lead['email']}|{lead['repo']}|{lead['stars']}★|{lead['topic']}")

    print(f"TOTAL:{len(all_leads)}")
    print(f"API_CALLS:{api_calls}")

if __name__ == '__main__':
    main()
