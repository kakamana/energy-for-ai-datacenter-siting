# Data Card - Data-Center Siting

## Dataset
| Layer | Source | Rows x cols | Purpose |
|-------|--------|-------------|---------|
| Candidate sites | Synthetic via `src/dc_siting/data.py` | 10,000 x 11 | MILP input |

## Schema
- `site_id` (str)
- `country` (categorical, ~30 country buckets)
- `region` (str, country-state code)
- `lat`, `lon` (float, plausible ranges per country)
- `grid_mix_renewable_pct` (float, 0-100)
- `climate_cooling_factor` (float, 0.5-1.6) - lower = colder = cheaper cooling
- `water_availability` (float, 0-1)
- `latency_ms_to_users` (float, ms to weighted user centroid)
- `land_cost` (float, USD per acre)
- `total_cost_usd` (float, derived)

## Known limits
- Synthetic; not for actual siting. Real coordinates are jittered country centroids.
- Cost is a simple weighted sum; real cost has nonlinearities (transmission upgrades, permitting timelines).

## PII
None - all features are operational/geographic.

## Splits
N/A; this is an optimization input, not a learned model.

## Reproducing
```bash
python -m dc_siting.data
```
Deterministic seed = 42.
