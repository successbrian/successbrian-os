# Verified GitHub fallback for crypto-scout

Session date: 2026-09-11

## Why this path was used

Reddit and Twitter were blocked by network policy. YouTube discovery produced low yield and the DB was already saturated with crypto-scout records. The working fallback was GitHub Search API repository discovery followed by recent commit author extraction.

## Proven queries

Use these five queries, three repositories per query:

- `bitcoin ethereum language:go`
- `bitcoin ethereum language:python`
- `defi ethereum smart contract`
- `lightning network bitcoin`
- `bitcoin language:c`

The unauthenticated GitHub limits observed were 60 core requests/hour and 10 search requests/hour. Keep the run within those limits.

## Reliable execution pattern

1. Snapshot current `people.people` and `people.emails` counts for `source='crypto-scout'`.
2. Probe one repository commit endpoint first with a hard timeout. Do not start a large parallel sweep until the probe returns valid JSON.
3. Fetch a bounded number of recent commits from the selected repositories. Use `curl --connect-timeout` and `--max-time` (or an equivalent bounded client) so one stalled request cannot consume the cron window.
4. Parse commit author name and email. Keep only plausible real names and non-generic, non-noreply emails. Reject bot/one-token names, GitHub noreply addresses, role addresses, and obvious generic domains.
5. Deduplicate against all of `people.emails` and normalized `(first_name,last_name)` pairs, not only against `crypto-scout` rows.
6. Insert in one database transaction. Recheck both email and name collisions inside the transaction, insert the person with `source='crypto-scout'`, `tags=['crypto']`, and `status='new'`, then insert the email with `ON CONFLICT DO NOTHING`.
7. Read back the joined `people.people`/`people.emails` rows and report the evidence repository for every inserted prospect.

## Verified outcome from this run

Seven net-new prospects were inserted and read back successfully:

- Silvio Marano — `silvio.smh17@yahoo.it` — `SMH17/bitcoin-hacking-tools`
- Timur Badretdinov — `destinerx@gmail.com` — `Destiner/blocksmith`
- Oleg Andreev — `oleganza@gmail.com` — `oleganza/CoreBitcoin`
- Peter Neuroth — `pet.v.ne@gmail.com` — `ElementsProject/lightning`
- Yunshi Sun — `yunshi@renproject.io` — `renproject/multichain`
- Jaz Gulati — `jaskaran.g15@gmail.com` — `renproject/multichain`
- Omar Ganiev — `beched@decurity.io` — `Decurity/semgrep-smart-contracts`

## Pitfalls

- A long-running Python GitHub sweep can exceed the cron window even when individual requests are intended to be bounded. Probe first, use hard subprocess timeouts, and keep the candidate set small.
- Do not treat a channel or repository name as a person's name. Require a plausible author name from the source record.
- Do not report a write as successful until the joined rows are read back from PostgreSQL.
