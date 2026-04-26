# Business Requirements - Data-Center Siting Optimizer

## 1. Problem Statement
Hyperscale AI data-centers are siting-constrained by **grid headroom**, **renewable share**, **water availability**, **latency to user populations**, and **land/permitting cost**. Decision-makers need a tool that takes constraints (e.g. "renewable share >= 60%, latency <= 80 ms to EU users") and returns a ranked, defensible shortlist of sites, with the cost trade-off explicit.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Infrastructure planner | Defensible siting shortlist | Top-10 with dual-value sensitivity |
| Sustainability lead | Honest renewable mix | Selected portfolio's weighted renewable% reported |
| Treasury | Capital cost discipline | Cost breakdown line-by-line |
| Public-affairs | Permit-risk visibility | Land + water flags surfaced |

## 3. Business Objectives
1. Solve a MILP for `n=10` site selection in under 2 s on the demo corpus.
2. Surface **dual values** for the binding constraints so the planner can see "if I relax water by X, cost falls by Y".
3. Show a **greedy baseline** alongside the optimum to make the value of optimization visible.

## 4. KPIs
| KPI | Definition | Target |
|-----|-----------|--------|
| Mean cost (top-10) | Average objective across selected sites | minimize |
| Renewable share | Weighted by site capacity | >= 60% |
| Latency feasibility | % selected sites within latency budget | 100% |
| Solve time | wall time for a 10-pick MILP | <= 2 s |

## 5. Scope
**In scope:** site shortlisting given constraints; sensitivity via duals; greedy comparison.
**Out of scope:** detailed permitting; long-run capex schedules; supply-chain (chip availability is project #129).

## 6. Constraints & Assumptions
- Cost/land/water are synthetic, scaled to plausible orders of magnitude.
- Latency proxy: `latency_ms_to_users` is treated as a constraint upper bound, no traffic model.
- Single-region selection per pick; portfolio diversification is a future extension.
