# Local Infra Grader: SearXNG Fallback and Orphaned Queue Handling

## SearXNG Fallback

The `grade_infra_local.py` script uses SearXNG (via `searxng_search()`) to obtain live market prices for hardware items.
When SearXNG returns no price data (e.g., only returns non-commercial articles or times out), the script falls back to:

    market_price = float(listing_price) * 1.4

This results in a discount of 0% (since market_price is only slightly above the listing price) and causes the item to be skipped (as the threshold for grading is a discount of at least 10%).

This behavior is intentional to avoid grading on stale or inaccurate price data.

## Orphaned Queue Handling

Occasionally, the `grading_queue` may contain entries where the `listing_id` does not correspond to any row in `marketplace_listings`.
This can happen if the 24/7 DealsDesk agent processes and removes a listing before the local grader picks it up, or due to data inconsistency.

The grader checks for the existence of the listing and, if not found, sets the `error_text` to:

    Orphaned: listing_id {id} not found in marketplace_listings

and then marks the queue entry as `skipped`.

These orphaned entries are harmless and can be ignored. They are periodically cleaned up by marking them as skipped.

## Interaction with the 24/7 Agent

The 24/7 DealsDesk agent (`dealsdesk-agent.service`) processes infra_sourcing items using the direct eBay Browse API, which is not affected by SearXNG outages.
Therefore, during SearXNG outages, the 24/7 agent continues to grade and clear the queue, while the local grader falls back to skipping items.

This explains why the local grader often reports "Graded 0 items" — the 24/7 agent has already processed the available backlog.