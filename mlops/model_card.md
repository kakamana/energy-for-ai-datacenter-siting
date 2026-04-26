# Model Card - DC Siting Optimizer

## Intended use
Planning aid for hyperscale data-center siting. Returns a ranked top-N with cost, renewable, and latency badges.

## Inputs
Synthetic candidate-site corpus (`data/processed/sites.parquet`).

## Algorithm
- MILP via PuLP + CBC (open source).
- Greedy baseline for comparison.
- LP relaxation for dual values on binding constraints.

## Limitations
- Synthetic costs - not for actual capex decisions.
- Hard constraints only on latency, water; renewable as soft (weighted-mean) constraint.
- Single-region selection; portfolio diversification is a future extension.

## Ethical considerations
- "Lowest cost" alone is not sufficient when local water stress is acute - a stress flag is surfaced per selected site.
- Documents that "highest renewable share" can mean displacing local renewable supply from grid customers.
