"""MILP and greedy siting solvers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd
import pulp


@dataclass
class SitingConstraints:
    n: int = 10
    renewable_pct_min: float = 60.0     # weighted-average >= this
    latency_max_ms: float = 80.0        # hard upper bound per site
    water_min: float = 0.4              # hard lower bound per site


def filter_hard(df: pd.DataFrame, c: SitingConstraints) -> pd.DataFrame:
    """Apply per-site hard constraints (latency, water) before optimization."""
    return df[
        (df["latency_ms_to_users"] <= c.latency_max_ms)
        & (df["water_availability"] >= c.water_min)
    ].copy()


def solve_greedy(df: pd.DataFrame, c: SitingConstraints) -> pd.DataFrame:
    """Filter + sort by total_cost_usd; take the top-n. Ignores renewable mix."""
    feas = filter_hard(df, c)
    return feas.nsmallest(c.n, "total_cost_usd").assign(method="greedy")


def solve_milp(df: pd.DataFrame, c: SitingConstraints) -> tuple[pd.DataFrame, dict]:
    """Solve the MILP and return (selected_sites, dual_values).

    Variables: x_i in {0,1} for i in feasible set.
    Objective: min sum c_i x_i.
    Constraints:
        sum x_i = n
        sum r_i x_i >= rho * n
    Per-site latency / water already filtered out.
    Dual values come from the LP relaxation (MILP duals are not standard).
    """
    feas = filter_hard(df, c).reset_index(drop=True)
    if len(feas) < c.n:
        raise ValueError(f"only {len(feas)} sites feasible, need {c.n}")

    prob = pulp.LpProblem("siting", pulp.LpMinimize)
    x = {
        i: pulp.LpVariable(f"x_{i}", lowBound=0, upBound=1, cat=pulp.LpBinary)
        for i in feas.index
    }
    prob += pulp.lpSum(feas["total_cost_usd"][i] * x[i] for i in feas.index)
    prob += pulp.lpSum(x[i] for i in feas.index) == c.n, "pick_n"
    prob += (
        pulp.lpSum(feas["grid_mix_renewable_pct"][i] * x[i] for i in feas.index)
        >= c.renewable_pct_min * c.n
    ), "renew_share"

    prob.solve(pulp.PULP_CBC_CMD(msg=False))
    chosen = [i for i in feas.index if pulp.value(x[i]) is not None and pulp.value(x[i]) > 0.5]
    selected = feas.loc[chosen].copy().assign(method="milp")

    # LP relaxation for dual values
    relax = pulp.LpProblem("siting_relax", pulp.LpMinimize)
    xr = {
        i: pulp.LpVariable(f"xr_{i}", lowBound=0, upBound=1, cat=pulp.LpContinuous)
        for i in feas.index
    }
    relax += pulp.lpSum(feas["total_cost_usd"][i] * xr[i] for i in feas.index)
    pick_n = pulp.lpSum(xr[i] for i in feas.index) == c.n
    renew_share = (
        pulp.lpSum(feas["grid_mix_renewable_pct"][i] * xr[i] for i in feas.index)
        >= c.renewable_pct_min * c.n
    )
    relax += pick_n, "pick_n"
    relax += renew_share, "renew_share"
    relax.solve(pulp.PULP_CBC_CMD(msg=False))
    duals: dict[str, Optional[float]] = {}
    for name in ("pick_n", "renew_share"):
        try:
            duals[name] = relax.constraints[name].pi
        except (KeyError, AttributeError):
            duals[name] = None

    return selected, duals


def cost_breakdown(selected: pd.DataFrame) -> dict:
    """Aggregate cost + renewable mix across selected sites."""
    if selected.empty:
        return {"total_cost_usd": 0.0, "weighted_renewable_pct": 0.0, "n": 0}
    return {
        "total_cost_usd": float(selected["total_cost_usd"].sum()),
        "weighted_renewable_pct": float(selected["grid_mix_renewable_pct"].mean()),
        "n": int(len(selected)),
    }
