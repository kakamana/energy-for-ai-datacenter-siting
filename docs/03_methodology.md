# Methodology - Data-Center Siting Optimizer

## 1. Decision variables
For each candidate site $i \in \{1, \dots, N\}$:

$$ x_i \in \{0, 1\} \quad \text{(select site } i \text{ or not)} $$

## 2. Objective
Minimize total weighted cost:

$$ \min \sum_{i=1}^{N} c_i \, x_i $$

where $c_i$ is the synthetic `total_cost_usd` per site (energy + cooling + land + risk premium).

## 3. Constraints
- **Pick exactly $n$ sites:** $\sum_i x_i = n$.
- **Renewable mix lower bound:** $\sum_i r_i x_i \geq \rho \cdot n$, where $r_i$ is the site's renewable% and $\rho$ is the user-supplied threshold.
- **Latency upper bound:** $x_i = 0$ for any $i$ with $\ell_i > L_{\max}$.
- **Water availability lower bound:** $w_i \geq w_{\min}$ for $x_i = 1$.

## 4. LP relaxation and dual values
Relax $x_i \in [0,1]$ to obtain a continuous LP; the resulting **shadow prices** on the renewable, latency, and water constraints quantify the marginal cost of tightening or relaxing each constraint by one unit.

## 5. Greedy baseline
Filter sites by hard constraints (latency, water), sort by `total_cost_usd`, take top-$n$. The MILP gain over greedy comes from the renewable-share constraint, which couples sites.

> Production model is cvxpy + a commercial MIP solver. Notebook demo uses
> PuLP + the bundled open-source CBC, plus the greedy baseline - this keeps it
> Dataiku-compatible (no extra system deps).

## 6. Inputs
- Site features: `country, region, lat, lon, grid_mix_renewable_pct, climate_cooling_factor, water_availability, latency_ms_to_users, land_cost`.
- Derived: `total_cost_usd = land_cost + power_cost(climate) + water_premium(water) + permit_risk(country)`.

## 7. Evaluation
- Compare MILP vs greedy on (mean cost, renewable share at selection, latency-feasibility%).
- Report dual values per binding constraint.
- Sensitivity sweep on `rho` and `L_max`; show the Pareto frontier.

## 8. References
- Wolsey - *Integer Programming*, 2nd ed., 2020.
- Lulli & Sen - *Mixed-integer recourse models for siting*, 2004.
- Ren et al. - *Making AI Less "Thirsty"* (water footprint of LLM training/inference), 2023.
- Masanet et al. - *Recalibrating global data center energy-use estimates*, Science 2020.
- IEA - *Data Centres and Data Transmission Networks*, 2024.
