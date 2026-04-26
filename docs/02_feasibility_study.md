# Feasibility Study - Data-Center Siting

## 1. Data feasibility
- **Synthetic corpus:** `src/dc_siting/data.py` generates >= 10,000 candidate sites across ~30 country buckets with plausible distributions for grid renewable share, climate cooling factor, water availability, latency to user-population centroids, and land cost per acre.
- **Production extension:** join real datasets (IEA grid mix, World Resources Institute Aqueduct, RIPE Atlas latency, OpenStreetMap land-use) - the model interface is the same.

## 2. Technical feasibility
- **Algorithmic shortlist**
  - MILP via PuLP + CBC (open source) for the demo. cvxpy + commercial solver for prod.
  - Greedy baseline: sort by `total_cost` after constraint filter, take top-N.
  - LP relaxation for dual values.
- **Compute:** trivial; `n=10` selection over 10k sites solves in <2 s on a laptop.

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1x small container | ~$8 |
| Storage | ~$1 |
| **Total** | **~$9 / mo** |

**Value:** even shaving 5% off a multi-billion-dollar siting decision is a multi-million-dollar saving.

## 4. Operational feasibility
- **Re-solve cadence:** on demand; planner-driven.
- **Audit trail:** save `(constraints, ranked_sites, dual_values)` per solve.

## 5. Ethical feasibility
- Publish total water footprint and announced renewable share alongside the top-N - not just cost.
- "Lowest cost" cannot be the sole optimality story when local water stress is acute.

## 6. Recommendation
**Go.** The MILP demo is small, reproducible, and the value of the dual-values panel is uncommon in public siting tools.
