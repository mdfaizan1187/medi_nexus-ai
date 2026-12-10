# Submission hardening changes

This handoff pass made the following source changes:

- Added stable, bounded-page retrieval to `Repository.list()`; unbounded reads now continue across pages instead of stopping at one 500-row request.
- Removed the fixed 500-batch cap from inventory listing and summaries.
- Added deterministic ID tie-breaking to paged repository reads.
- Fixed the inventory adjustment route so it serializes and returns the adjustment result.
- Added the missing source migration for the atomic adjustment RPC used by the backend, and placed receipt/adjustment migrations in the ordered database migration folder.
- Scoped facility expiry-alert reads through the owning inventory batches rather than querying a non-existent `facility_id` column on the alerts table.
- Corrected the inventory status interpretation to use the schema's `available` status and changed forecasting/decision/facility dashboard stock calculations to use eligible, reservation-aware quantities.
- Replaced illustrative dashboard chart series with actual authorized summary metrics and removed the false impression that fabricated chart values were live analytics.
- Added frontend environment template, architecture, API, AI methodology, deployment and release documentation.

The SQL migration is additive and has not been applied to any remote database. The production database must be checked before applying it to avoid reapplying an already-installed function.
