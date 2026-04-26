# Evaluation Plan - Data-Center Siting

## 1. Headline scorecard
| Method | Mean cost | Renewable% | Latency-feas | Solve time |
|--------|-----------|------------|--------------|------------|
| Greedy baseline | - | - | - | - |
| MILP (CBC) | - | - | - | - |

## 2. Sensitivity sweeps
- `rho` (renewable share) in {0.3, 0.5, 0.6, 0.7, 0.8} -> mean cost, feasibility.
- `L_max` (latency cap) in {30, 60, 90, 120} ms -> mean cost.
- `w_min` (water availability) in {0.2, 0.4, 0.6} -> mean cost.

## 3. Dual values
For each binding constraint, report shadow price; rank constraints by binding frequency across the sweeps.

## 4. Robustness
- Inject 10% noise on `total_cost_usd`; measure solution stability (top-10 overlap).
- Drop the latency constraint; quantify cost reduction.

## 5. Deployment readiness
- [ ] MILP solves in <= 2 s on the 10k-site demo
- [ ] /optimize_siting returns dual values
- [ ] UI shows ranked sites with constraint badges
- [ ] Ethical-note banner about water stress
