# Extraction Checklist

Detailed checklist for extracting public features from founder strategy documents.

## Pre-Extraction

- [ ] Identify all strategy docs loaded (skills, markdown files, references)
- [ ] Map the founder's public/private boundary rules from their docs
- [ ] Note which features are branded/specific vs generic/repeatable

## Per-Candidate Evaluation

### Generality Test
- [ ] Would an entrepreneur without this founder's data benefit from this pattern?
- [ ] Is the workflow platform-agnostic (not tied to one founder's stack)?
- [ ] Does the pattern work across niches/industries?

### Leak Test
- [ ] Does it include specific revenue/financial numbers? → FAIL → PRIVATE
- [ ] Does it name specific products/affiliates the founder promotes? → FAIL → PRIVATE
- [ ] Does it include founder's personal stories/biographical details? → FAIL → PRIVATE
- [ ] Does it reveal scraping/enrichment techniques? → FAIL → PRIVATE
- [ ] Does it include operational specifics (agent names, schedules, configs)? → FAIL → PRIVATE
- [ ] Does it include vendor vetting results? → FAIL → PRIVATE

### Value Test (rank by)
- [ ] How much time/effort does this save the target buyer?
- [ ] How hard would it be to build this from scratch without the pattern?
- [ ] Does it de-risk a known pain point (content creation, SEO, distribution)?

## Output Structure

1. Sort all PUBLIC-SHIP candidates by (value, generality)
2. Write one-line description per feature
3. Note source doc for each
4. List PRIVATE items separately with reason for exclusion

## Common Pitfalls

- **Borderline revenue data**: If a scoring formula uses revenue as a weight (e.g., "EPC × quality"), describe the concept generically ("revenue-weighted scoring") without including actual numbers.
- **Named tools**: The pipeline/toolchain concept is public; specific vendor names and configurations are private. Describe as "email delivery service" not "Amazon SES."
- **Frameworks with specifics**: The framework generalizes; the specific numbers don't. Extract the framework, drop the numbers.
