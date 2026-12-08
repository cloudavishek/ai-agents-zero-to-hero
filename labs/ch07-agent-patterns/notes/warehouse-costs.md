# Warehouse costs

The warehouse bill was about 38,000 INR in November 2026. Most of the cost comes from the dashboard refresh queries.
Queries are cancelled after 300 seconds. When the warehouse is busy, a task can fail with TimeoutError; waiting 10 minutes and retrying usually works.
