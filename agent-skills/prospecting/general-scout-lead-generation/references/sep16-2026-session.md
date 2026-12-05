# Sep 16 2026 Session — General Scout Lead Generation

## Results
- **484 new leads**: 56 podcast RSS + 428 TX Notary
- Podcast RSS: rotated to 134 service-trade terms, 1,094 podcasts checked, 163 unique emails, 56 inserts, 0 role-email
- TX Notary: 571,021 records fetched, 428 inserts, 417/428 are office@ role-email
- Licensing combined: 0 inserts (all cross-join rejections)

## TX Notary Pitfalls

### Socrata column gotcha: $select=phone,address causes HTTP 400. Use only first_name, last_name, email_address.
### SKIP_PREFIXES gap: Must include office, help, reception, reservations (dataset is 97% role-email).
### Python regex: \m/\M are PostgreSQL-only; use \b in Python scripts.

## General Pitfall
count(boolean_expr) counts non-NULL, not TRUE. Use count(*) FILTER (WHERE condition).
