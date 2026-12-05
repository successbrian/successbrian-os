# AnythingLLM Workspace Inventory (Jul 12, 2026)

Queried directly from `anythingllm.workspaces` via `sudo -u postgres psql -d anythingllm`.

## All Workspaces

| ID | Name | Slug |
|----|------|------|
| 1 | K11-Alpha Workspace | k11-alpha-workspace |
| 2 | test | successbrian-ecosystem |
| 3 | Oliabo Campaign | oliabo-campaign |
| 4 | Infrastructure & Nodes | infrastructure-and-nodes |
| 5 | SuccessBrian Skills | successbrian-skills |
| 6 | gamma-intel | gamma-intel |
| 45 | Developer Hub | developer-hub |
| 46 | Deal Desk | deal-desk |
| 47 | CryptoStreemz | cryptostreemz |
| 48 | ContactFlowCRM | contactflowcrm |
| 49 | A2A Hub | a2a-hub |
| 50 | SuccessBrianOS | successbrianos |
| 51 | Ecosystem Policies & SOP | ecosystem-policies-and-sop |
| 52 | Brian Personal Knowledge | brian-personal-knowledge |
| 53 | PC Builds & Hardware | pc-builds-and-hardware |
| 54 | PC Builds & Hardware (dup) | pc-builds-and-hardware-32056614 |

## API Keys (from anythingllm.api_keys)

| ID | Secret |
|----|--------|
| 1 | brx-f0e823115544-437ca8b9d060 |
| 2 | nova-test-secret-12345 |
| 3 | VBTC234-NV6MSC0-HSR4AY6-H59G68H |

## Notes

- Workspace IDs jump from 6 to 45 — 38 workspaces were created and deleted, or the DB had a migration that left gaps.
- Workspace 53 and 54 are duplicate names ("PC Builds & Hardware") — one has a disambiguated slug. Possible stale or accidental duplicate.
- Workspace 2 slug is `successbrian-ecosystem` while name is `test` — name was changed at some point but slug wasn't regenerated.
