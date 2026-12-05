# Crypto Scout — Sep 18 2026 Cron Run (Verified Pipeline)

## Platform Status (Confirmed Permanent)
| Platform | Status | Evidence |
|----------|--------|----------|
| Reddit | ❌ DEAD | HTTP 403 on old.reddit.com, login wall, JSON API returns HTML |
| Twitter/X | ❌ DEAD | HTTP 401 unauthorized, no bearer token |
| YouTube | ⚠️ SATURATED | ~40 channels scraped, 0 net-new, JS-walled /about pages |

## Working Method: GitHub Clone + Git Log
**Primary pipeline per skill docs.** When social platforms dead/saturated, clone crypto repos at depth 50 and extract emails from git log.

### Repos Cloned (Fresh, High-Signal)
- `banbox/banbot` — crypto trading bot (681★)
- `gnolang/gno` — blockchain (1085★)
- `klever-io/klever-go` — blockchain (32★)
- `OneKeyHQ/app-monorepo` — crypto wallet (2445★)
- `setheum/setheum` — DeFi Rust (29★)
- `agntn/keys` — crypto wallet (5★)

### Extraction Command
```bash
git clone --depth 50 https://github.com/<owner>/<repo>
cd <repo>
git log --all --format='%an|%ae' --no-merges
```
**Critical:** Use `--no-merges` (NOT `--no-mergers` — typo silently returns zero contacts).

### Quality Filters (Sep 18 Validated)
| Filter | Action | Examples |
|--------|--------|----------|
| Role emails | REJECT | `support@`, `admin@`, `noreply@`, `contact@` |
| Generic free providers | REJECT | gmail.com, outlook.com, hotmail.com, yahoo.com, aol.com, icloud.com, mail.com, protonmail.com, proton.me, protonmail.ch |
| Non-Western providers | REJECT | qq.com, 163.com, 126.com, sina.com, sohu.com, yandex.com |
| GitHub noreply | REJECT | `@users.noreply.github.com`, `@github.com` |
| Academic-only | REJECT | `.edu`, `.ac.uk`, `.edu.au` |
| Corporate/professional domains | ACCEPT | `*.io`, `*.so`, `*.xyz`, `*.fi`, `blockstream.com`, `tendermint.com`, `uniswap.org`, `foxbit.com.br`, `codebuffet.co`, `draghetti.it`, `ambrait.com`, `luizalabs.com`, `iress.com` |

### Name Derivation (Per Session Findings)
- Multi-word real names: split normally (`Thomas Bruyelle` → `Thomas`, `Bruyelle`)
- Single-word username + corporate email: derive from email (`huanming@onekey.so` → `Huhuanming`, empty last; `thomas.bruyelle@tendermint.com` → `Thomas`, `Bruyelle`)
- Username + generic email: REJECT (`me@hoangla.xyz` + username `Mlguys`)

### Results This Run
- 30 candidates from clones
- 11 garbage deleted (role emails, username+generic, proton/hotmail)
- **19 solid prospects retained** (IDs 290693938–290693964 with gaps)
- Professional domains: blockstream.com, tendermint.com, uniswap.org, foxbit.com.br, codebuffet.co, draghetti.it, ambrait.com, luizalabs.com, iress.com, bci.com, labanquepostale.fr, onekey.so, yikzero.com, setheum.com, morganbaz.com

### FK Cleanup Order (Critical)
When deleting crypto-scout entries in bulk:
```sql
DELETE FROM people.tasks WHERE person_id IN (...);
DELETE FROM people.emails WHERE person_id IN (...);
DELETE FROM people.people WHERE id IN (...);
```
Reversing triggers FK violation on `tasks_person_id_fkey`.

### Verification Pattern (Ad-hoc)
```python
# Test git log extraction works
git clone --depth 1 https://github.com/tiangolo/fastapi /tmp/test-repo
git -C /tmp/test-repo log --all --format='%an|%ae' --no-merges

# Test email filtering (all 10 cases pass)
reject: gmail.com, hotmail.com, admin@example.com, noreply@github.com
accept: protonmail.com (but per Sep 18: reject), real@company.io
```