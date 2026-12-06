# Data Lens

Exploratory data analysis workbench: a Django API and small dashboard for uploading a CSV and getting descriptive statistics, correlations, histograms and a simple linear regression - all computed from scratch in pure Python (no pandas, no numpy).

Built as a hands-on data-science portfolio piece: the same workflow an analyst runs when first exploring a dataset.

## Endpoints
- `GET /api/health` - liveness
- `GET/POST /api/datasets` - list / create (JSON `{"name", "csv"}` or `{"sample": true}`)
- `GET /api/datasets/<id>` - metadata + preview rows
- `GET /api/datasets/<id>/describe[?column=c]` - count, mean, median, std, min/max, quartiles per column
- `GET /api/datasets/<id>/correlation?x=a&y=b` - Pearson r
- `GET /api/datasets/<id>/regression?x=a&y=b` - OLS slope, intercept, R-squared
- `GET /api/datasets/<id>/histogram?column=c&bins=n` - histogram buckets
- `GET /` - dashboard that exercises the API

## Implementation
- `eda/stats.py` - mean, median, sample variance/std, linear-interpolated quantiles, Pearson correlation, ordinary least squares with R-squared, histogram bucketing. Pure Python, non-numeric cells skipped.
- SQLite storage via Django ORM; datasets stored as JSON columns/rows.
- 19 tests: unit tests for every statistic and API tests for every endpoint (`python3 -m django test --settings=config.settings`).

## Deploy
Vercel Python runtime, empty `vercel.json`, SQLite at `DB_PATH=/tmp/db.sqlite3`, migrations run from `config/wsgi.py` on cold start.
