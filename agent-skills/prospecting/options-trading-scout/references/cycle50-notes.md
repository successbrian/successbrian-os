# Options Trading Scout — Cycle 50 (Aug 18, 2026)

## Result
**20 net-new prospects inserted** (DB: 936 → 956 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. IDs 237950861–237950898 (gaps due to shared sequence).

## Strategy: 9 fresh search angles (cycle-49 recommendations + retries)
Unauthenticated GitHub search (7s throttle, per_page=12), `git clone --depth 50` + `git log --format=%an|%ae`.

### Angles used
| Angle | total | returned | yield |
|-------|-------|----------|-------|
| `options greeks cpp` | 39 | 12 | fresh (C++ Greeks repos) |
| `variance gamma options python` | 5 | 5 | 1 (Jaikrit Ahuja) |
| `sabr model options python` | 16 | 12 | 5 |
| `exotic options pricing cpp` | 5 | 5 | 0 (kaanutkuy handled) |
| `black scholes matlab` (retry) | 29 | 12 | fresh (was total=None in c48) |
| `options chain analysis python` (retry) | 44 | 12 | 2 (Justin/Jarrett Boice) |
| `options pricing cpp` | 160 | 12 | fresh (p4 territory) |
| `variance gamma model python` | 4 | 4 | 2 (Gian Marco Oddo) |
| `sabr options python` | 23 | 12 | 5 |

69 unique repos → 72 candidate emails → 20 net-new after dedup.

## Inserted (20)
Chiedza Chandiwana, Chirag Agarwal, Deepak Bohra, Erick Muro, Gian Marco Oddo, Gianni Marchetti, Jaikrit Ahuja, Kshitij Bhandari, Mengfei Zhang, Phoenix Ye, Yuqing Yan, Neelesh Kumar, Victor Maury, Wiktor Grocholewski, Adelaide Robert, Justin Boice, Jarrett Boice, Florian Daunay, Sihan Liang, Abhilash Erramshetti.

**Strongest:** Phoenix Ye (Berkeley, SABR conditional MC), Adelaide Robert (EPFL, advanced derivatives), Gian Marco Oddo (OptionPricingFFT ★6), Mengfei Zhang (cryptovol-python), Sihan Liang (CUHK-Shenzhen, SABR).

## Key findings
- **Email dedup caught 16 candidates already in people.emails** — these repos (sfeirc/Options-pricer, GasparCoquet, arishadjiky, psicaek, randolphnkonda, eliasroub, kaanutkuy, libapatrik, adelaiderobert, nylahnylah, Idriss-Afra, quynhnguyen, PratyushGupta7, ThomasSylvestKirk, Ajay-Singh5, alex1999tirado, AnshDani2004) were mined in a prior (unrecorded) cycle. The skill's "Already in DB" list is truncated and can't be relied on — ALWAYS run email IN() dedup before insert.
- **`black scholes matlab` + `options chain analysis python` both worked this cycle** (returned total=29 and 44 respectively), resolving the cycle-48 `total=None` mystery — it was rate-limiting/transient, not a dead angle.
- **Handle-to-name recovery still essential** — ~13 of 20 came from single-token git handles where email local-part confirmed the name (Elias Roubache, Kaan Utku, Victor Maury, Wiktor Grocholewski, Patrik Liba, Adelaide Robert, Nylah Bardell, Idriss Afra, Quynh Nguyen, Pratyush Gupta, Thomas Sylvest Kirk, Justin/Jarrett Boice, Florian Daunay, Abhilash Erramshetti, Sihan Liang, Neelesh Kumar). All of the recovered ones EXCEPT the 20 inserted were already in DB.
- **Corporate/platform emails filtered:** @jagotagroup.com (Yogesh Jagota), @thehedgedesk.com (justinhdesk), @augmedix.com (Kevin Gao — already in DB), Apple private-relay (Rishi Shimpi), Tailscale .ts.net (csfeir), .fritz.box local (Erick Muro alt), .local (AlessandroBifulco alt).
- **Common-name full-table dedup** caught nothing new this cycle (all 20 already clean), but 16 were caught by email IN() dedup first.

## Recommended for Cycle 51
- `options pricing cpp` page 4-8 (160-repo pool, only p1 processed).
- `black scholes matlab` page 2-3 (29 repos, p1 only).
- `options chain analysis python` page 2-3 (44 repos).
- `sabr model options python` page 2 (16 repos).
- New angles: `heston model options cpp`, `options pricing fsharp`, `options local volatility python`, `quantlib python options greeks`.
