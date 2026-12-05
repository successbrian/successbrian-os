# Real psql -c Shell Escaping Failures

## Failure 1: Semicolon in text value
**Command:**
```bash
psql -h localhost -U successbrian -d ecosystem_central -c "INSERT INTO successbrian_os.enrichment_throughput_history (blockers) VALUES ('Table public.people_emails does not exist; Table public.msv_results does not exist; V4Pro unavailable');"
```
**Error:** `/usr/bin/bash: eval: line 3: syntax error near unexpected token ')'`
**Root cause:** psql sees first `;` as end of statement, second half becomes invalid SQL.

## Failure 2: Parentheses in text value
**Command:**
```bash
psql -h localhost -U successbrian -d ecosystem_central -c "INSERT INTO public.second_brain (content) VALUES ('Blockers: (1) table missing, (2) V4Pro unavailable (-0.07 USD), (3) no address column');"
```
**Error:** `/usr/bin/bash: eval: line 3: syntax error near unexpected token ')'`
**Root cause:** Bash interprets `()` as subshell delimiters.

## Failure 3: Mixed semicolons + parentheses
**Command:**
```bash
psql -h localhost -U successbrian -d ecosystem_central -c "INSERT INTO ... VALUES ('(1) public.people_emails missing; (2) public.msv_results missing');"
```
**Error:** Same as Failure 2 — both characters trigger bash subshell interpretation.

## Fix Verified
All three failures resolved by using heredoc or psycopg2 parameterized queries.