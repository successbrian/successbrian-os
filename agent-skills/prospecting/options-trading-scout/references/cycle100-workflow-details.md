# Options Trading Scout Cycle 100 Workflow Details (Aug 28, 2026)

## Proven Pipeline from Cycle 100
Cycle 100 produced 19 clean net-new options-trading prospects with 100% personal-email coverage using this refined workflow:

### Phase 1: GitHub Search
Search for high-star options-trading projects (sort=stars, per_page=10):
- `options strategy wheel language:python`
- `thetagang + theta gang trading`  
- `topic:options-trading`
- `covered call language:python`
- `wheel strategy`
- `options pricing language:python`
- `tastytrade strategy`

### Phase 2: Author Extraction
Two-tier approach based on repo author count:
1. **Commits API** for repos with <50 unique authors:
   - Extract `(name, email)` from `GET /repos/{owner}/{repo}/commits?per_page=30`
   - Dedup within repo, filter `@users.noreply.github.com` + bot names
2. **Direct Clone** for repos with ≥50 unique authors:
   - `git clone --depth 80 --filter=blob:none --single-branch`
   - `git log --format='%an|%ae' | sort -u` to get full author list
   - Zero API rate limits, complete history

### Phase 3: Dedup & Validation
- **Cross-repo dedup**: `SELECT lower(email) FROM people.emails WHERE lower(email) IN (...)`
- **Email validation**: Block local hostnames, corporate/bot domains, QQ-family emails
- **Name validation**: Reject single tokens, initials-only, names with digits, handle/brand surnames
- **Name recovery**: Prefer email local-part (john.doe → John Doe), fallback to git name if multi-token

### Phase 4: Special Cases
- **Project-name-as-author pattern**: If commit author matches project name (e.g., "Pasha Capital"), use GitHub Users API to get real person
- **Batch insertion**: Single transaction with `BEGIN; ... COMMIT;` using CTE and `currval()` for FK reference

## Key Findings from Cycle 100
1. **Tastytrade SDK ecosystem** yielded 6/19 leads (42%) - add to rotation
2. **High-star (>500★) repos** are most reliable - focus on these first
3. **Direct clone > commits API** for high-author repos (50+ contributors)
4. **Reddit/Twitter/YouTube** are 100% dead for scout-insert (use only GitHub)