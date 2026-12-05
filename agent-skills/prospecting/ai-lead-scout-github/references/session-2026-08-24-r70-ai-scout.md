# R70 AI-Scout Session (Aug 24, 2026)

Full-contributor sweep (`git clone --filter=blob:none --no-checkout`) of 6 repos (1 FRESH + 5 re-mines).

## Result
- 386 raw authors → 265 net-new emails → 238 net-new people (after name-dedup consolidation)
- 27 name-variant dupes merged (13 within-batch + 14 cross-batch)
- 100% email coverage
- DB: 12,693 → 12,931

## Repos harvested (mark done)
| Repo | Stars | Status | Raw authors | Note |
|------|-------|--------|-------------|------|
| microsoft/agent-framework | 5000 | FRESH (never harvested) | 86 | microsoft AI-SDK agent-framework repo; ~20 @microsoft.com + community |
| microsoft/autogen | 45000 | re-mine (was 6 leads) | ~190 | full-contributor sweep unlocked 6→190 (depth-50 under-counted) |
| NVIDIA/NeMo-Guardrails | 5000 | re-mine (was 2) | 69 | ~25 @nvidia.com llm-security engineers |
| microsoft/ai-agents-for-beginners | 4000 | re-mine (was 3) | 30 | |
| microsoft/magentic-ui | 1500 | re-mine (was 1) | 20 | |
| microsoft/mcp-gateway | 1500 | re-mine (was 1) | 3 | |

## New garbage patterns caught
- Cluster-hostname domain: `ppampanelli@batch-block1-1001.cm.cluster` (`.cluster` suffix)
- Fake-TLD: `@nvidia.cp` (`.cp` not a valid ccTLD)
- `root@` role prefix: `Ash Bhardwaj <root@majestik.net>`
- icloud.com name/email mismatch: `liyuan851277048@icloud.com` = "Ethan Clarke"
- Add `.cluster` to bad-domain suffixes, `root` to BAD_EMAIL_PREFIXES, `icloud.com` to personal-domain mismatch check

## NAME-DEDUP CONSOLIDATION PROCEDURE (new)
Email-only dedup (R32 standard) leaves name-variant dupes (same person, different email). Consolidate AFTER bulk insert, WITHIN MINUTES (before enrichment daemon creates FK rows — at ~10min only people.tasks existed, trivial to delete).

1. **Within-batch dup groups** (same first+last, all ids in this batch): keep MIN(id), re-point other emails, delete dup people.
2. **Cross-batch dupes** (pre-existing record with different email): keep OLDER record, re-point new email, delete new person — but ONLY when email local-part confirms same person.

Email local-part confirmation examples (merged):
- `cgillum@gmail.com` vs `cgillum@microsoft.com` = Chris Gillum
- `dicolomb@microsoft.com` vs `colombod@me.com` = Diego Colombo
- `apadmakumar@nvidia.com` vs `aishwarya.padmakumar.9.6@gmail.com` = Aishwarya Padmakumar
- `jaalber@microsoft.com` vs `jacob.alber@microsoft.com` = Jacob Alber

Famous dupes merged: Victor Dibia, Jacob Alber, Chris Gillum, Jamie Magee, Leonardo Pinheiro, Aishwarya Padmakumar, Diego Colombo, Shawn Henry, Lili Xu, Andreas Volkmann, Doug Schwartz, Henry Tu, Caleb Courier, Alex Reibman.

Left 2 ambiguous common-name dupes (NO local-part match, don't risk wrong-merge):
- Drew Gillson (drew.gillson@gmail.com vs drew@gravity.foundation)
- Li Jiang (lijiang1@microsoft.com vs bnujli@gmail.com)

## Cleanup SQL pattern (for next time)
```sql
BEGIN;
-- re-point emails from dup to canonical
UPDATE people.emails SET person_id = {canonical} WHERE person_id = {dup};
-- delete enrichment tasks (created within minutes)
DELETE FROM people.tasks WHERE person_id = {dup};
-- (check other FK tables: phones/addresses/social_profiles/bios/urls/etc. — delete any rows)
DELETE FROM people.people WHERE id IN ({dup_list});
COMMIT;
```

## Still-untouched for R71
- microsoft/semantic-kernel JS/.NET siblings (java done R69)
- google/gemini-cli + microsoft/autogen-studio via API commit fetch (clone auth-gated)
- huggingface/smolagents depth re-mine
- mcp-iot (never found)
- guardrails siblings (NeMo auth-gated)
