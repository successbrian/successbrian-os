# cycle96 — bnb-bsc + 0x + monero re-mine, 10 leads, DB 1295→1305

**Date:** 2026-08-26
**DB state at start:** 1,295 crypto-scout people, 1,323 emails (cs_emails.txt: 2,493,460 distinct lowercased, cs_names.txt: 1,295)
**Filter used:** `/tmp/cs_filter_with_monero.py` (cycle95+ adds monero dump to repos list — same as `cs_filter_cycle90.py` but with monero-project_monero_authors.txt appended)
**Author dumps used:** All from `/tmp/cs83_authors/` — bnb-bsc, 0x-protocol, safe-contracts, rippled, radix-scrypto, hedera-services, aptos-core, monero. No re-clone.

## Cycle workflow (now standard, cycle96 confirmed)

1. **Regenerate dedup from live DB FIRST** (the on-disk dumps are always one cycle stale):
   ```bash
   PGPASSWORD=your-password-here psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
     -c "SELECT lower(email) FROM people.emails WHERE email IS NOT NULL GROUP BY lower(email);" \
     > /tmp/cs_emails.txt
   PGPASSWORD=your-password-here psql -h /var/run/postgresql -U successbrian -d people_unified -t -A \
     -c "SELECT first_name || ' ' || last_name FROM people.people WHERE source='crypto-scout' \
         AND first_name IS NOT NULL AND last_name IS NOT NULL;" \
     > /tmp/cs_names.txt
   ```
2. **Run filter:** `python3 /tmp/cs_filter_with_monero.py > /tmp/cs_fresh_cycle96.txt`
3. **Pick 10 from output** — prefer bnb-bsc/0x-protocol (richest), then monero (small but high-signal ProtonMail), skip known-flagged names.
4. **Pre-insert EMAIL dedup** (point-lookup against people.emails — index hits `idx_emails_lower_email`):
   ```bash
   for email in ...; do
     psql ... -t -A -c "SELECT id, source FROM people.emails WHERE lower(email)='$email' LIMIT 1;"
   done
   ```
5. **Pre-insert NAME dedup** (NEW in cycle96, point-lookup against people.people — uses `idx_people_name_lower`):
   ```bash
   for row in "First Last" ...; do
     psql ... -t -A -c "SELECT id, source FROM people.people \
       WHERE lower(first_name)=lower('$FN') AND lower(last_name)=lower('$LN') LIMIT 1;"
   done
   ```
6. **Swap any collisions** (v1 → v2 → v3 is normal, expect 0-3 swaps).
7. **Insert with single-file CTE pattern** (10 atomic blocks, one `psql -f`).

## Filter output (120 fresh total)

| Repo | Fresh count |
|------|------------|
| bnb-bsc | 52 |
| 0x-protocol | 23 |
| aptos-core | 37 |
| safe-contracts | 2 |
| monero | 6 |
| rippled | 0 |
| radix-scrypto | 0 |
| hedera-services | 0 |

## v1 selections (10 initial) — 3 cross-source name collisions caught

| # | First | Last | Email | Source | Status |
|---|-------|------|-------|--------|--------|
| 1 | Chawin | Aiemvaravutigul | nick41746@hotmail.com | bnb-bsc | ✅ clean |
| 2 | Gaurav | Dhiman | newmanifold000@gmail.com | bnb-bsc | ✅ clean |
| 3 | Manav | Darji | manavdarji.india@gmail.com | bnb-bsc | ✅ clean |
| 4 | Park | Changwan | pcw109550@gmail.com | bnb-bsc | ✅ clean |
| 5 | Suriyaa | Sundararuban | isc.suriyaa@gmail.com | bnb-bsc | ✅ clean |
| 6 | Lawrence | Forman | ftp.dump@gmail.com | 0x-protocol | ✅ clean |
| 7 | Lucman | Abdulrachman | fencim_land2@yahoo.com | 0x-protocol | ✅ clean |
| 8 | Romain | Butteaud | romain.butteaud@gmail.com | 0x-protocol | ✅ clean |
| 9 | Shahar | Soel | shahar.soel@gmail.com | 0x-protocol | ✅ clean |
| 10 | Hinto | Janai | hinto.janai@protonmail.com | monero | ✅ clean |

**v1 swaps made:**
- **Domino Valdano** (dominoplural@gmail.com, bnb-bsc) → caught at 148685132|fec_donor_2022 → replaced with Romain Butteaud
- **Tristan King** (tristan.king@gmail.com, 0x-protocol) → caught at 225714793|migrated_clean:msv-relative → replaced with Shahar Soel
- **Josh Rose** (josh.r.rose@gmail.com, 0x-protocol) → caught at 84049022|fec_donor_2022 → replaced (would have been second v2 swap after Romain)

Also filtered out at pre-insert (not in final 10): Ha Dang/Ha Ang (cross-repo dvietha@gmail.com dup), Ukasz Zimnoch (Ł mangled), Fabio B (initial-only), Ryan Lee (gibberish), Junha Park (dual emails 0xjunha+vjunhav), Weiliang Li (novelty), Zhiltsov Nick (Last-First order), Cole Munz (munzzyy1@proton.me already in DB), Ishan Arora (ishanarora@gmail.com already in DB), Justin Berman (justinberman@protonmail.com already in DB).

## Inserted (DB 1295 → 1305, ids 269817493–269817502)

```
269817493  Chawin     Aiemvaravutigul  nick41746@hotmail.com
269817494  Gaurav     Dhiman           newmanifold000@gmail.com
269817495  Manav      Darji            manavdarji.india@gmail.com
269817496  Park       Changwan         pcw109550@gmail.com
269817497  Suriyaa    Sundararuban     isc.suriyaa@gmail.com
269817498  Lawrence   Forman           ftp.dump@gmail.com
269817499  Lucman     Abdulrachman     fencim_land2@yahoo.com
269817500  Romain     Butteaud         romain.butteaud@gmail.com
269817501  Shahar     Soel             shahar.soel@gmail.com
269817502  Hinto      Janai            hinto.janai@protonmail.com
```

## Pool status (post-cycle)

- **bnb-bsc ~46 clean remain** (still richest pool, ~92% depleted since cycle83's 148 fresh)
- **0x-protocol ~20 remain** (down from 68 in cycle83)
- **aptos-core ~36 remain** (mostly flagged pseudonyms/mismatches — declining)
- **monero ~5 remain** (53 authors extracted at depth ~50; full-history would surface more)
- **safe-contracts ~1-2 remain** (was 8 in cycle83)
- **rippled, radix-scrypto, hedera-services = 0** (saturated)

## New findings

- **Cross-source name dedup is now mandatory pre-insert** (was optional). The email dedup gives false confidence — name collisions on different emails (fec_donor, msv-relative) bypass it entirely. v1→v2→v3 swap loop is now the standard pattern; expect 0-3 swaps per cycle. See SKILL.md pitfall "Cross-source NAME collisions bypass email dedup (Aug cycle96)".
- **Yahoo.com is a viable pool contributor** (Lucman Abdulrachman / fencim_land2@yahoo.com) — already in the filter's PERSONAL list but rarely picked because most cycles sample gmail/proton. Don't skip yahoo.com candidates.
- **dfinity/ic confirmed dead end** (cycle96 depth 100 clone: 0 personal emails, all @dfinity.org corporate). Retire from unmined-candidates list.
- **monero is small but high-signal** — only 6 fresh in cycle96 but includes ProtonMail (Hinto Janai) which is a strong privacy/crypto-ethos signal.

## Next cycle suggestions

- **Bias bnb-bsc + 0x-protocol** for the next 2-3 cycles (~66 candidates across both) — top-off the two richest pools.
- **Or open a fresh L1** — sui/ton re-mine, sui-core full-history, or one of the unexplored candidates (dfinity confirmed dead, but try `tezos/tezos` depth 100, `casper-network/casper-node` depth 100, or `avalanche-interchain/icm-services`).
- **Or deepen monero** — the depth-50 extract only got 53 authors; `--filter=blob:none --no-checkout` on monero would surface the full contributor history (probably 200+ authors, ~30+ clean personal).
